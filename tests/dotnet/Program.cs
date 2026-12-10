using RadianN.Logic7400;
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;

using var document = JsonDocument.Parse(File.ReadAllText(args[0]));
var tested = new HashSet<string>();
int count = 0;
foreach (var scenario in document.RootElement.EnumerateArray())
{
    string id = scenario.GetProperty("id").GetString();
    var connections = scenario.TryGetProperty("connect", out var map)
        ? map.EnumerateObject().ToDictionary(property => property.Name, property => property.Value.GetString())
        : null;
    var circuit = new Circuit();
    var ticks = scenario.TryGetProperty("timingTicks", out var configuration)
        ? configuration.EnumerateArray().Select(value => value.GetInt32()).ToArray()
        : null;
    Device device = circuit.Add("D", id, connections, ticks);
    foreach (JsonElement step in scenario.GetProperty("steps").EnumerateArray())
    {
        count++;
        foreach (var entry in step.GetProperty("drive").EnumerateObject())
            circuit.Drive(device.Net(entry.Name), (Level)entry.Value.GetInt32());
        circuit.Step();
        foreach (var entry in step.GetProperty("expect").EnumerateObject())
        {
            Level actual = device.Read(entry.Name);
            Level expected = (Level)entry.Value.GetInt32();
            if (actual != expected)
                throw new Exception($"{id} pin {entry.Name}: expected {expected}, got {actual}");
        }
    }
    tested.Add(id);
}
if (tested.Count != Circuit.Models.Count) throw new Exception("Incomplete catalog coverage");

var bus = new Circuit();
var connectionsToBus = new Dictionary<string, string> { ["3"] = "bus" };
Device a = bus.Add("A", "74x125", connectionsToBus);
Device b = bus.Add("B", "74x125", connectionsToBus);
bus.Pull("bus", Level.High);
bus.Drive(a.Net(1), Level.High);
bus.Drive(b.Net(1), Level.High);
bus.Step();
if (bus.Read("bus") != Level.High) throw new Exception("Pull-up not resolved");
bus.Drive(a.Net(2), Level.Low);
bus.Drive(a.Net(1), Level.Low);
bus.Step();
if (bus.Read("bus") != Level.Low) throw new Exception("Strong low must beat pull-up");
bus.Drive(b.Net(2), Level.High);
bus.Drive(b.Net(1), Level.Low);
bus.Step();
if (bus.Read("bus") != Level.X) throw new Exception("Bus conflict must resolve to X");

Console.WriteLine($"{tested.Count} models, {count} steps");
