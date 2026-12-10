using System;
using System.Collections.Generic;
using System.Linq;
using static RadianN.Logic7400.Level;

namespace RadianN.Logic7400
{
    public enum Level { Low, High, X, Z }

    public sealed class Port
    {
        public string Pin { get; }
        public string Name { get; }
        public string Direction { get; }

        internal Port(string row)
        {
            var fields = row.Split('|');
            Pin = fields[0];
            Name = fields[1];
            Direction = fields[2];
        }
    }

    public sealed class Model
    {
        public string Id { get; }
        public string Reference { get; }
        public IReadOnlyList<Port> Ports { get; }
        internal string[] Gates { get; }
        internal Level Initial { get; }

        internal Model(string id, string reference, string[] ports, string[] gates, Level initial)
        {
            Id = id;
            Reference = reference;
            Ports = Array.AsReadOnly(ports.Select(row => new Port(row)).ToArray());
            Gates = gates;
            Initial = initial;
        }
    }

    public sealed class Device
    {
        private readonly Circuit circuit;
        private readonly Dictionary<string, string> terminals;

        public Model Model { get; }

        internal Device(Circuit circuit, Model model, Dictionary<string, string> terminals)
        {
            this.circuit = circuit;
            this.terminals = terminals;
            Model = model;
        }

        public string Net(string pin) => terminals[pin];
        public string Net(int pin) => Net(pin.ToString(System.Globalization.CultureInfo.InvariantCulture));
        public Level Read(string pin) => circuit.Read(Net(pin));
        public Level Read(int pin) => circuit.Read(Net(pin));
    }

    public sealed class Circuit
    {
        private static readonly Dictionary<string, Level> Constants = new Dictionary<string, Level>
        {
            ["#0"] = Low, ["#1"] = High, ["#X"] = X, ["#Z"] = Z
        };
        private static readonly Dictionary<string, Model> Catalog =
            GeneratedCatalog.Models.ToDictionary(model => model.Id, StringComparer.Ordinal);

        public static IReadOnlyList<Model> Models { get; } = Array.AsReadOnly(GeneratedCatalog.Models);

        private readonly HashSet<string> instances = new HashSet<string>(StringComparer.Ordinal);
        private readonly HashSet<string> nets = new HashSet<string>(Constants.Keys, StringComparer.Ordinal);
        private readonly List<Node> nodes = new List<Node>();
        private readonly Dictionary<string, Level> drives = new Dictionary<string, Level>(StringComparer.Ordinal);
        private readonly Dictionary<string, Level> pulls = new Dictionary<string, Level>(StringComparer.Ordinal);
        private Dictionary<string, Level> values = new Dictionary<string, Level>(Constants, StringComparer.Ordinal);

        private static Level Read(Dictionary<string, Level> net, string key) =>
            net.TryGetValue(key, out var value) ? value : Z;

        public Device Add(string instance, string modelId, IReadOnlyDictionary<string, string> connections = null) =>
            Add(instance, modelId, connections, null);

        public Device Add(string instance, string modelId, IReadOnlyDictionary<string, string> connections,
            IReadOnlyList<int> timingTicks)
        {
            if (string.IsNullOrEmpty(instance) || instance.StartsWith("#", StringComparison.Ordinal) ||
                instance.Contains("/@") || instances.Contains(instance))
                throw new ArgumentException("Invalid or duplicate instance name", nameof(instance));
            if (!Catalog.TryGetValue(modelId, out var model))
                throw new ArgumentException("Unknown model: " + modelId, nameof(modelId));
            if (timingTicks != null)
            {
                int channels = model.Gates.Count(row => IsTimed(row.Substring(0, row.IndexOf('|'))));
                if (timingTicks.Count != channels || timingTicks.Any(tick => tick < 1))
                    throw new ArgumentException("Provide a positive tick count for each timing channel", nameof(timingTicks));
            }
            var ports = model.Ports.ToDictionary(port => port.Pin, StringComparer.Ordinal);
            if (connections != null)
            {
                foreach (var connection in connections)
                {
                    if (!ports.TryGetValue(connection.Key, out var port) ||
                        port.Direction == "power" || port.Direction == "ground" || port.Direction == "nc" ||
                        port.Direction == "expander" || port.Direction == "analog")
                        throw new ArgumentException("Pin cannot be connected: " + connection.Key, nameof(connections));
                    var name = connection.Value;
                    if (string.IsNullOrEmpty(name) || name.StartsWith("#", StringComparison.Ordinal) || name.Contains("/@"))
                        throw new ArgumentException("Invalid net name: " + name, nameof(connections));
                }
            }

            var terminals = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (var port in model.Ports)
            {
                string name = instance + "." + port.Pin;
                if (port.Direction == "power") name = "#1";
                else if (port.Direction == "ground") name = "#0";
                else if (port.Direction == "analog") name = "#Z";
                else if (connections != null && connections.TryGetValue(port.Pin, out var assigned)) name = assigned;
                terminals.Add(port.Pin, name);
                nets.Add(name);
            }
            string Wire(string key)
            {
                if (Constants.ContainsKey(key)) return key;
                if (!terminals.TryGetValue(key, out var name)) name = instance + "/@" + key;
                nets.Add(name);
                return name;
            }

            int channel = 0;
            foreach (var row in model.Gates)
            {
                var fields = row.Split('|');
                var output = fields[1].Split(' ').Select(Wire).ToArray();
                var input = fields[2].Split(' ').Select(Wire).ToArray();
                int ticks = IsTimed(fields[0]) ? (timingTicks?[channel++] ?? 1) : 0;
                nodes.Add(new Node(fields[0], output, input, model.Initial, ticks));
            }
            instances.Add(instance);
            return new Device(this, model, terminals);
        }

        private void RequireDriveable(string net)
        {
            if (!nets.Contains(net) || Constants.ContainsKey(net))
                throw new ArgumentException("Net cannot be driven: " + net, nameof(net));
        }

        public void Drive(string net, Level value)
        {
            RequireDriveable(net);
            if (value == Z) drives.Remove(net);
            else if (value == Low || value == High || value == X) drives[net] = value;
            else throw new ArgumentOutOfRangeException(nameof(value));
        }

        public void Pull(string net, Level value)
        {
            RequireDriveable(net);
            if (value == Z) pulls.Remove(net);
            else if (value == Low || value == High) pulls[net] = value;
            else throw new ArgumentOutOfRangeException(nameof(value));
        }

        public Level Read(string net)
        {
            if (!nets.Contains(net)) throw new ArgumentException("Unknown net: " + net, nameof(net));
            return Read(values, net);
        }

        public void Step()
        {
            var candidate = values;
            var sequential = nodes.Where(node => node.Sequential).ToArray();
            var memory = sequential.ToDictionary(node => node, node => node.Memory);
            for (int round = 0; round < 512; round++)
            {
                candidate = Settle(candidate, memory);
                var next = new Dictionary<Node, State>();
                bool changed = false;
                foreach (var node in sequential)
                {
                    State before = memory[node];
                    State after = node.Ticks == 0
                        ? NextMemory(node, candidate, before)
                        : NextTimed(node, candidate, before, round == 0);
                    changed |= before.Q != after.Q || before.Qn != after.Qn;
                    next.Add(node, after);
                }
                memory = next;
                if (changed) continue;
                values = candidate;
                foreach (var entry in memory) entry.Key.Memory = entry.Value;
                return;
            }
            throw new InvalidOperationException("Sequential circuit did not settle");
        }

        private Dictionary<string, Level> Settle(Dictionary<string, Level> candidate, Dictionary<Node, State> memory)
        {
            for (int pass = 0; pass < 512; pass++)
            {
                var next = new Dictionary<string, Level>(drives, StringComparer.Ordinal);
                foreach (var node in nodes)
                {
                    if (memory.TryGetValue(node, out var state))
                    {
                        Emit(next, node.Output[0], state.Q);
                        if (node.Output.Length == 2) Emit(next, node.Output[1], state.Qn);
                    }
                    else Emit(next, node.Output[0], Evaluate(node, candidate));
                }
                foreach (var entry in pulls)
                    if (Read(next, entry.Key) == Z) next[entry.Key] = entry.Value;
                foreach (var entry in Constants) next[entry.Key] = entry.Value;
                if (nets.All(net => Read(next, net) == Read(candidate, net))) return next;
                candidate = next;
            }
            throw new InvalidOperationException("Combinational circuit did not settle");
        }

        private static void Emit(Dictionary<string, Level> next, string net, Level value)
        {
            var previous = Read(next, net);
            if (value != Z && value != previous) next[net] = previous == Z ? value : X;
        }

        private static Level Binary(Level value) => value == Low || value == High ? value : X;
        private static Level Invert(Level value) => value == Low ? High : value == High ? Low : X;

        private static Level Fold(Level[] inputs, Level controlling)
        {
            if (inputs.Contains(controlling)) return controlling;
            Level other = Invert(controlling);
            return inputs.All(value => value == other) ? other : X;
        }

        private static Level Evaluate(Node node, Dictionary<string, Level> candidate)
        {
            var input = node.Input.Select(net => Read(candidate, net)).ToArray();
            var a = input[0];
            switch (node.Operation)
            {
                case "BUF": return Binary(a);
                case "DEFAULT": return Binary(a == Z ? input[1] : a);
                case "NOT": return Invert(a);
                case "AND": return Fold(input, Low);
                case "NAND": return Invert(Fold(input, Low));
                case "OR": return Fold(input, High);
                case "NOR": return Invert(Fold(input, High));
                case "XOR":
                    if (input.Any(value => value == X || value == Z)) return X;
                    return (Level)input.Aggregate(0, (sum, value) => sum ^ (int)value);
                case "MUX":
                    if (a == Low) return Binary(input[1]);
                    if (a == High) return Binary(input[2]);
                    return input[1] == input[2] ? Binary(input[1]) : X;
                case "TRI":
                    return input[1] == Low ? Z : input[1] == High ? Binary(a) : X;
                case "OC": return a == High ? Z : Binary(a);
                default: throw new InvalidOperationException("Unsupported operation " + node.Operation);
            }
        }

        private static bool IsTimed(string op) =>
            op == "OSC" || op == "PULSE" || op == "PULSE_ONCE" || op == "PULSE_NO_CLEAR";

        private static State NextTimed(Node node, Dictionary<string, Level> candidate, State before, bool advance)
        {
            Level enable = Read(candidate, node.Input[0]);
            int remaining = Math.Max(0, before.Remaining - (advance ? 1 : 0));
            if (node.Operation == "OSC")
            {
                if (enable != High)
                {
                    Level idle = Invert(enable);
                    return new State(idle, Invert(idle), enable);
                }
                if (remaining > 0) return new State(before.Q, Invert(before.Q), enable, remaining);
                Level wave = before.Clock == High ? Invert(before.Q) : Low;
                return new State(wave, Invert(wave), enable, node.Ticks);
            }

            Level clear = Read(candidate, node.Input[1]);
            if (clear != High)
            {
                Level inactive = clear == Low ? Low : X;
                bool armed = clear == Low && (before.Armed || enable == Low);
                return new State(inactive, Invert(inactive), enable, 0, clear, armed);
            }
            bool once = node.Operation == "PULSE_ONCE";
            bool resetTrigger = before.Control == Low && node.Operation != "PULSE_NO_CLEAR" &&
                (!once || before.Armed);
            if (enable == High && (before.Clock == Low || resetTrigger) && (!once || remaining == 0))
                remaining = node.Ticks;
            Level value = remaining > 0 ? High : Low;
            return new State(value, Invert(value), enable, remaining, clear);
        }

        private static State NextMemory(Node node, Dictionary<string, Level> candidate, State before)
        {
            Level d = Read(candidate, node.Input[0]);
            Level trigger = Read(candidate, node.Input[1]);
            Level value = before.Q;
            if (node.Operation == "LATCH")
            {
                if (trigger == High) value = Binary(d);
                else if (trigger != Low && value != Binary(d)) value = X;
                return new State(value, Invert(value), trigger);
            }
            Level pre = Read(candidate, node.Input[2]), clr = Read(candidate, node.Input[3]);
            if (pre == Low && clr == Low) return new State(High, High, trigger);
            bool edge = node.Operation == "FALL"
                ? before.Clock == High && trigger == Low
                : before.Clock == Low && trigger == High;
            if (pre == Low && clr == High) value = High;
            else if (pre == High && clr == Low) value = Low;
            else if (pre != High || clr != High) value = X;
            else if (edge) value = Binary(d);
            else if (before.Q == High && before.Qn == High) value = X;
            return new State(value, Invert(value), trigger);
        }

        private readonly struct State
        {
            public readonly Level Q, Qn, Clock, Control;
            public readonly int Remaining;
            public readonly bool Armed;

            public State(Level q, Level qn, Level clock, int remaining = 0, Level control = X, bool armed = false)
            {
                Q = q;
                Qn = qn;
                Clock = clock;
                Control = control;
                Remaining = remaining;
                Armed = armed;
            }
        }

        private sealed class Node
        {
            public readonly string Operation;
            public readonly string[] Output, Input;
            public readonly bool Sequential;
            public readonly int Ticks;
            public State Memory;

            public Node(string operation, string[] output, string[] input, Level initial, int ticks)
            {
                Operation = operation;
                Output = output;
                Input = input;
                Ticks = ticks;
                Sequential = ticks > 0 || operation == "RISE" || operation == "FALL" || operation == "LATCH";
                Memory = new State(initial, Invert(initial), X);
            }
        }
    }
}
