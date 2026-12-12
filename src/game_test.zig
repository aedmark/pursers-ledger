//! Tests for The Purser's Ledger: the script compiles, and the crossing does what the story needs.
//! `zig build test` runs these from the project root. Add a test for each puzzle you write.
const std = @import("std");
const bespoke = @import("bespoke");
const testing = std.testing;

const SCRIPT_PATH = "scripts/main.bespoke";

/// A compiled script with its world, ready to tick headless.
const Game = struct {
    source: []u8,
    world: bespoke.World,
    spatial: bespoke.SpatialSystem,
    compiled: bespoke.CompiledProgram,
    vm: bespoke.VM,

    fn init(self: *Game) !void {
        self.source = try std.Io.Dir.cwd().readFileAlloc(testing.io, SCRIPT_PATH, testing.allocator, .limited(1 << 20));
        self.world = try bespoke.World.init(testing.allocator, bespoke.world.DEFAULT_ARENA_SIZE);
        self.spatial = bespoke.SpatialSystem.init(testing.allocator);
        var files = bespoke.runner.ScriptFiles.for_root(testing.io, ".");
        self.compiled = try bespoke.compiler.compile_source_with(testing.allocator, &self.world, &self.spatial, self.source, files.source());
        self.vm = try bespoke.host.init_vm(testing.allocator, &self.world, &self.spatial, &self.compiled);
        try bespoke.host.initialize_subsystems(&self.world, &self.compiled);
        // As every stock host does: top-level statements, the cast, then every routine.
        _ = try bespoke.host.start_script(&self.world, &self.spatial, &self.vm, &self.compiled);
    }

    fn deinit(self: *Game) void {
        self.vm.deinit();
        self.compiled.deinit();
        self.spatial.deinit();
        self.world.deinit();
        testing.allocator.free(self.source);
    }

    fn entity(self: *const Game, name: []const u8) bespoke.EntityId {
        return self.world.lookup_entity(name).?;
    }

    /// Fires a cue for Wren, as a click or a typed command would; it runs on the next tick.
    fn act(self: *Game, cue: []const u8, target: []const u8) !void {
        _ = try self.vm.fire_cue(&self.compiled, cue, self.entity("Wren"), self.entity(target), null);
        try self.run(1);
    }

    /// Puts the stage in another room, as walking through its door would.
    fn go(self: *Game, scene: []const u8) !void {
        try self.vm.transition_to_scene(self.entity(scene));
    }

    /// Answers the open dialogue with option `index` (from 0) and lets it play on.
    fn answer(self: *Game, index: usize) !void {
        try testing.expect((try self.vm.choose(index)) != null);
        try self.run(2);
    }

    fn run(self: *Game, ticks: usize) !void {
        for (0..ticks) |_| _ = try bespoke.host.tick(&self.vm, &self.compiled);
    }

    fn holds(self: *const Game, relation: []const u8, subject: []const u8, object: ?[]const u8) bool {
        const rel = self.world.lookup_relation(relation) orelse return false;
        const subj = self.world.lookup_entity(subject) orelse return false;
        const obj: ?u32 = if (object) |o| (self.world.lookup_entity(o) orelse return false).to_int() else null;
        return self.world.find_first(subj, rel, obj) != null;
    }

    /// The room an actor stands in. The engine's supported API has no call for this, so it reads
    /// the spatial graph, which docs/API.md lists as internal (FRICTION.md F12).
    fn room_of(self: *const Game, actor: bespoke.EntityId) ?bespoke.EntityId {
        const wp = self.spatial.get_current_waypoint(actor) orelse return null;
        return (self.spatial.graph.get_waypoint(wp) orelse return null).room;
    }

    fn score(self: *const Game) []const u8 {
        const id = bespoke.display.current_score_entity(&self.world, self.vm.current_scene) orelse return "";
        return self.world.get_entity_name(id) orelse "";
    }
};

test "the script compiles" {
    const source = try std.Io.Dir.cwd().readFileAlloc(testing.io, SCRIPT_PATH, testing.allocator, .limited(1 << 20));
    defer testing.allocator.free(source);
    var files = bespoke.runner.ScriptFiles.for_root(testing.io, ".");
    try testing.expect(bespoke.compiler.check_source_with(testing.allocator, source, files.source()).is_valid);
}

test "on the promenade Wren overhears the Countess and the Doctor, and the valve starts hissing" {
    var game: Game = undefined;
    try game.init();
    defer game.deinit();
    try testing.expectEqualStrings("Cruise", game.score());
    try game.run(210);
    try testing.expect(game.holds("Heard", "Wren", "GraceSlip"));
    try testing.expect(game.holds("Heard", "Wren", "CustomsWarning"));
    // Tellwright worked in the engine gallery, out of Wren's sight.
    try testing.expect(game.holds("Tampered", "Valve", null));
    try testing.expect(!game.holds("Saw", "Wren", "Governors"));
    try testing.expectEqualStrings("Alarm", game.score());
    try game.run(120);
    try testing.expect(!game.holds("Heard", "Wren", "Registry"));
}

test "in the engine gallery Wren sees Tellwright at the valve and hears Lark plan her wedding" {
    var game: Game = undefined;
    try game.init();
    defer game.deinit();
    try game.go("EngineGallery");
    try game.run(320);
    try testing.expect(game.holds("Saw", "Wren", "Governors"));
    try testing.expect(game.holds("Saw", "Wren", "Valve"));
    try testing.expect(game.holds("Heard", "Wren", "Registry"));
    try testing.expect(!game.holds("Heard", "Wren", "GraceSlip"));
}

test "mending the valve stops the alarm and saves the landing" {
    var game: Game = undefined;
    try game.init();
    defer game.deinit();
    try game.run(210);
    try game.act("Uses", "Valve");
    try testing.expect(!game.holds("Tampered", "Valve", null));
    try testing.expect(game.holds("Mended", "Valve", null));
    try testing.expect(game.holds("Saw", "Wren", "Filings"));
    // A rule sees the facts as they stood at the end of the previous tick.
    try game.run(1);
    try testing.expectEqualStrings("Cruise", game.score());
    try game.run(240);
    try testing.expect(!game.holds("RoughLanding", "Cormorant", null));
}

test "an unmended valve brings a rough landing" {
    var game: Game = undefined;
    try game.init();
    defer game.deinit();
    try game.run(430);
    try testing.expect(game.holds("RoughLanding", "Cormorant", null));
}

test "passengers walk to the door before they leave a room" {
    var game: Game = undefined;
    try game.init();
    defer game.deinit();
    // Tellwright waits 50 ticks at the bow, then walks aft to the promenade door before he is
    // set down at the saloon door. A cross-room walk with no door walk first changes his room
    // on the next tick, which is the vanishing this test guards against.
    const tellwright = game.entity("Tellwright");
    try game.run(51);
    for (0..3) |_| {
        try game.run(1);
        try testing.expectEqual(game.entity("Promenade"), game.room_of(tellwright).?);
    }
    try game.run(30);
    try testing.expectEqual(game.entity("Saloon"), game.room_of(tellwright).?);
}

test "the ledger counts only true entries" {
    var game: Game = undefined;
    try game.init();
    defer game.deinit();
    try game.run(495);
    try testing.expect(game.holds("Docked", "Cormorant", null));
    // Options run Sabotage, A false name, Smuggling, Elopement.
    try game.answer(0); // Tellwright: Sabotage (true)
    try game.answer(3); // Marrow: Elopement (false)
    try game.answer(2); // Quint: Smuggling (true)
    try game.answer(3); // Lark: Elopement (true)
    try game.answer(0); // Hand over the ledger.
    try testing.expect(game.holds("Signed", "Wren", null));
    try testing.expect(game.holds("Correct", "Tellwright", null));
    try testing.expect(!game.holds("Correct", "Marrow", null));
    try testing.expect(game.holds("Correct", "Quint", null));
    try testing.expect(game.holds("Correct", "Lark", null));
}
