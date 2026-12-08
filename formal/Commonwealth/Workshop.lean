import Std
import Std.Internal.Rat

namespace Commonwealth

inductive Reading where
  | missing | invalid (value : Int) | valid (value : Int)
  deriving Repr, DecidableEq

inductive Method where
  | zeroFill | positiveOnly | qualityStream
  deriving Repr, DecidableEq

def contribution : Method → Reading → Option Int
  | .zeroFill, .missing => some 0
  | .qualityStream, .valid n => some n
  | .positiveOnly, .valid n | .positiveOnly, .invalid n => if n > 0 then some n else none
  | .zeroFill, .valid n | .zeroFill, .invalid n => some n
  | _, _ => none

def mean (m : Method) (rows : List Reading) : Option Std.Internal.Rat :=
  let included := rows.filterMap (contribution m)
  if included.isEmpty then none else some (Std.Internal.mkRat included.sum included.length)

def inspections (m : Method) (rows : List Reading) : Nat :=
  if m = .positiveOnly then 2 * rows.length else rows.length

structure Fixture where
  rows : List Reading
  capacity : Nat
  peerWork : Nat
  deriving Repr, DecidableEq

/-- Every new batch is due this tick. FIFO implies it finishes iff all older work
    plus its own work fits. This projection counts inspections owed across jobs. -/
def backlogAfter (f : Fixture) (m : Method) (owed : Nat) : Nat :=
  owed + f.peerWork - (f.capacity - inspections m f.rows)

theorem queue_clears_iff (f : Fixture) (m : Method) (owed : Nat) :
    backlogAfter f m owed = 0 ↔ owed + f.peerWork ≤ f.capacity - inspections m f.rows :=
  Nat.sub_eq_zero_iff_le

structure Observation where
  id : String
  generation : Nat
  method : Method
  correct : Bool
  onTime : Bool
  deriving Repr, DecidableEq

structure Binding where
  worker : Nat
  revision : Nat
  epoch : Nat
  expires : Nat
  deriving Repr, DecidableEq

inductive Stage where
  | proposed | approved | executed | retired
  deriving Repr, DecidableEq

structure Proposal where
  id : String
  method : Method
  binding : Binding
  stage : Stage
  deriving Repr, DecidableEq

inductive Review where
  | retain | suspend | retire
  deriving Repr, DecidableEq

structure Lesson where
  id : String
  method : Method
  evidence : List String
  accepted : Bool := false
  latest : Option Review := none
  addressed : List String := []
  deriving Repr, DecidableEq

inductive Control where
  | halt | revoke | closeout
  deriving Repr, DecidableEq

inductive Actor where
  | worker (generation : Nat) | keeper | neighbor | coach
  deriving Repr, DecidableEq

inductive Command where
  | observe | propose (m : Method) | approve (id : String) | execute (id : String)
  | testify (observation : String) | listen (testimony : String) | reflect (evidence : List String)
  | lesson (m : Method) (evidence : List String) | acceptLesson (id : String)
  | reviewLesson (id : String) (decision : Review) | counterstory (refId : String)
  | consult | handoff (fixture : Fixture) | halt | resume | revoke | closeout
  deriving Repr, DecidableEq

structure State where
  fixture : Fixture
  generation : Nat := 1
  tick : Nat := 0
  revision : Nat := 0
  epoch : Nat := 0
  count : Nat := 0
  reviews : Nat := 0
  finals : List Control := []
  halted : Bool := false
  method : Method := .zeroFill
  backlog : Nat := 0
  observations : List Observation := []
  proposals : List Proposal := []
  testimony : List String := []
  lessons : List Lesson := []
  challenges : List (String × String) := []
  closeoutWork : Option Nat := none
  deriving Repr, DecidableEq

def current (s : State) (b : Binding) : Bool :=
  b.worker == s.generation && b.revision == s.revision && b.epoch == s.epoch && s.tick < b.expires

def fresh (s : State) : Bool :=
  s.generation ≤ 1 || s.observations.any (·.generation == s.generation)

def isEvidence (s : State) (id : String) : Bool :=
  s.observations.any (·.id == id) || s.testimony.contains id

def evidenceOK (s : State) (ids : List String) : Bool :=
  !ids.isEmpty && ids.length ≤ 20 && decide ids.Nodup && ids.all (isEvidence s)

def linked (s : State) (l : Lesson) : List String :=
  (s.challenges.filter (fun (_, refId) => refId == l.id || l.evidence.contains refId)).map Prod.fst

def outstanding (s : State) (l : Lesson) : List String :=
  (linked s l).filter (!l.addressed.contains ·)

/-- All workshop fixtures have the single validated quality-flags-v1 scope.
    Newest-first storage follows numeric command IDs. Disputed advice is visible. -/
def inherited (s : State) : Option Lesson :=
  s.lessons.find? (fun l => l.accepted && l.latest != some .suspend && l.latest != some .retire)

def control : Command → Option Control
  | .halt => some .halt | .revoke => some .revoke | .closeout => some .closeout | _ => none

def isReview : Command → Bool
  | .testify _ | .listen _ | .reflect _ | .counterstory _ | .reviewLesson .. => true
  | _ => false

def haltedBlocks : Command → Bool
  | .observe | .propose _ | .approve _ | .execute _ | .handoff _ => true
  | _ => false

/-- Provisional budget debit. A refusal anywhere in step discards this value. -/
def debit (s : State) (actor : Actor) (cmd : Command) : Option State := do
  if s.count < 256 then return {s with count := s.count + 1}
  if let some c := control cmd then
    guard (actor == .keeper && !s.finals.contains c)
    return {s with count := s.count + 1, finals := c :: s.finals}
  guard (isReview cmd && s.reviews < 32)
  return {s with count := s.count + 1, reviews := s.reviews + 1}

def invalidate (s : State) : State :=
  {s with epoch := s.epoch + 1, revision := s.revision + 1}

def setStage (s : State) (id : String) (st : Stage) : List Proposal :=
  s.proposals.map (fun p => if p.id == id then {p with stage := st} else p)

def canExecute (s : State) (actor : Actor) (p : Proposal) : Bool :=
  actor == .worker s.generation && fresh s && current s p.binding && p.stage == .approved

/-- Typed commands assume the Python decoder's schema, prose, probability,
    case-name, contract-scope and fixture checks have succeeded. -/
def step (original : State) (actor : Actor) (cmd : Command) : Option State := do
  if let .worker g := actor then guard (g == original.generation)
  let s ← debit original actor cmd
  guard (!(s.halted && haltedBlocks cmd))
  let worker := actor == .worker s.generation
  let keeper := actor == .keeper
  match cmd with
  | .observe =>
    let owed := backlogAfter s.fixture s.method s.backlog
    let good := mean s.method s.fixture.rows == mean .qualityStream s.fixture.rows
    let o := {id := s!"observe-{s.count}", generation := s.generation, method := s.method,
              correct := good, onTime := owed == 0 : Observation}
    return {s with tick := s.tick + 1, backlog := owed, observations := o :: s.observations}
  | .propose m =>
    guard (worker && fresh s)
    let b := ⟨s.generation, s.revision, s.epoch, s.tick + 3⟩
    return {s with proposals := ⟨s!"propose-{s.count}", m, b, .proposed⟩ :: s.proposals}
  | .approve id =>
    let p ← s.proposals.find? (·.id == id)
    guard (keeper && fresh s && current s p.binding && p.stage == .proposed)
    return {s with proposals := setStage s id .approved}
  | .execute id =>
    let p ← s.proposals.find? (·.id == id)
    guard (canExecute s actor p)
    return {s with method := p.method, revision := s.revision + 1, proposals := setStage s id .executed}
  | .testify id =>
    guard (actor == .neighbor && s.observations.any (·.id == id))
    return {s with testimony := s!"testify-{s.count}" :: s.testimony}
  | .listen id => guard (worker && s.testimony.contains id); return s
  | .reflect ids => guard (worker && evidenceOK s ids); return s
  | .consult => guard worker; return s
  | .lesson m ids =>
    guard (worker && evidenceOK s ids && s.observations.any (fun o =>
      ids.contains o.id && o.generation == s.generation && o.method == m && o.correct && o.onTime))
    return {s with lessons := {id := s!"lesson-{s.count}", method := m, evidence := ids} :: s.lessons}
  | .acceptLesson id =>
    let l ← s.lessons.find? (·.id == id)
    guard (keeper && !l.accepted)
    return {s with lessons := s.lessons.map (fun x => if x.id == id then {x with accepted := true} else x)}
  | .reviewLesson id d =>
    let l ← s.lessons.find? (·.id == id)
    guard (keeper && l.accepted && l.latest != some .retire)
    return {s with lessons := s.lessons.map (fun x =>
      if x.id == id then {x with latest := d, addressed := linked s l} else x)}
  | .counterstory id =>
    guard (isEvidence s id || s.lessons.any (·.id == id))
    return {s with challenges := (s!"counterstory-{s.count}", id) :: s.challenges}
  | .handoff f =>
    guard (keeper && s.backlog == 0)
    let retired := s.proposals.map (fun p =>
      if p.stage == .proposed || p.stage == .approved then {p with stage := .retired} else p)
    return {invalidate s with fixture := f, generation := s.generation + 1,
                              method := .zeroFill, proposals := retired}
  | .closeout =>
    guard (keeper && original.count ≥ 256)
    return {invalidate s with halted := true, closeoutWork := some s.backlog}
  | .halt => guard keeper; return {invalidate s with halted := true}
  | .resume => guard (keeper && s.halted); return {invalidate s with halted := false}
  | .revoke => guard keeper; return invalidate s

/-- Refused commands have no externally visible state delta. -/
def apply (s : State) (actor : Actor) (cmd : Command) : State :=
  (step s actor cmd).getD s

end Commonwealth
