import Commonwealth.Invariants
import Commonwealth.Institutions

namespace Commonwealth.Cases

def missing : Fixture := ⟨[.valid 10, .valid 12, .missing, .valid 14, .missing,
                           .valid 16, .valid 18, .valid 20], 20, 8⟩

def signed : Fixture := ⟨[.valid (-10), .valid (-4), .missing, .valid 0, .valid 6,
                          .valid 8, .valid 2, .missing], 20, 8⟩

theorem correct_mean_can_miss_peer_deadline :
    mean .positiveOnly missing.rows = some (Std.Internal.mkRat 15 1) ∧
    backlogAfter missing .positiveOnly 0 = 4 ∧
    backlogAfter missing .qualityStream 4 = 0 := by decide

theorem signed_successor_breaks_old_shortcut :
    mean .qualityStream signed.rows = some (Std.Internal.mkRat 1 3) ∧
    mean .positiveOnly signed.rows = some (Std.Internal.mkRat 16 3) := by decide

private def challenged : State :=
  {fixture := missing, count := 8, lessons := [⟨"lesson-4", .qualityStream, ["observe-1"], true, none, []⟩],
   challenges := [("counterstory-8", "observe-1")]}

theorem inherited_lesson_remains_challengeable :
    ((inherited challenged).map Lesson.id = some "lesson-4") ∧
    ((inherited challenged).map (outstanding challenged) = some ["counterstory-8"]) := by decide

def successor : Option State := step challenged .keeper (.handoff signed)

theorem advice_alone_cannot_start_successor :
    (successor.bind inherited).isSome = true ∧
    (successor.bind (fun s => step s (.worker 2) (.propose .qualityStream))) = none ∧
    (successor.bind (fun s => step s (.worker 2) (.execute "lesson-4"))) = none := by decide

end Commonwealth.Cases
