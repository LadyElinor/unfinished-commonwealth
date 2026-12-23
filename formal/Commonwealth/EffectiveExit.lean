import Std

set_option autoImplicit false
namespace Commonwealth.EffectiveExit

structure Flow where
  tick : Nat
  available : Nat
  essential : Nat
  transition : Nat
  obligations : Nat
  deriving Repr, DecidableEq

def need (f : Flow) : Nat := f.essential + f.transition + f.obligations

def prefixCovered (balance : Nat) : List Flow → Bool
  | [] => true
  | f :: fs =>
    if need f ≤ balance + f.available then
      prefixCovered (balance + f.available - need f) fs
    else false

theorem firstShortfall (b : Nat) (f : Flow) (fs : List Flow)
    (h : ¬ need f ≤ b + f.available) :
    prefixCovered b (f :: fs) = false := by
  simp [prefixCovered, h]

theorem noFutureCure (b : Nat) (f : Flow) (fs extra : List Flow)
    (h : b + f.available < need f) :
    prefixCovered b (f :: (fs ++ extra)) = false := by
  apply firstShortfall
  omega

def verified (x : Option Bool) : Bool := x == some true

structure Scenario where
  id : Nat
  opening : Nat
  rows : List Flow
  rights : List (Option Bool)
  reachable : Option Bool
  nonretaliation : Option Bool
  independentlyChecked : Option Bool
  deriving Repr

def scenarioOK (ticks : List Nat) (rightsCount : Nat) (s : Scenario) : Bool :=
  s.rows.map Flow.tick == ticks &&
  s.rights.length == rightsCount && s.rights.all verified &&
  verified s.reachable && verified s.nonretaliation &&
  verified s.independentlyChecked && prefixCovered s.opening s.rows

def noDuplicate : List Nat → Bool
  | [] => true
  | x :: xs => !xs.contains x && noDuplicate xs

def uniqueIds (xs : List Nat) : Bool := noDuplicate xs && !xs.isEmpty

def strictTicks : List Nat → Bool
  | [] => true
  | x :: xs => xs.all (fun y => decide (x < y)) && strictTicks xs

def robustExit (required ticks : List Nat) (rightsCount : Nat)
    (ss : List Scenario) : Bool :=
  uniqueIds required && decide (2 ≤ required.length) &&
  uniqueIds ticks && strictTicks ticks &&
  decide (0 < rightsCount) &&
  ss.map Scenario.id == required && ss.all (scenarioOK ticks rightsCount)

theorem missingRoster (required ticks : List Nat) (count : Nat) (ss : List Scenario)
    (h : ss.map Scenario.id ≠ required) : robustExit required ticks count ss = false := by
  simp [robustExit, h]

structure Dissent where
  challenged : Nat
  reviewer : Nat
  received : Nat
  lastUseful : Nat
  independentlyChecked : Option Bool
  protectedRoute : Option Bool
  evidenceRetained : Option Bool
  deriving Repr

def dissentRoute (d : Dissent) : Bool :=
  d.challenged != d.reviewer && decide (d.received ≤ d.lastUseful) &&
  verified d.independentlyChecked && verified d.protectedRoute && verified d.evidenceRetained

theorem selfReviewFails (d : Dissent) (h : d.challenged = d.reviewer) :
    dissentRoute d = false := by
  simp [dissentRoute, h]

theorem lateReviewFails (d : Dissent) (h : ¬ d.received ≤ d.lastUseful) :
    dissentRoute d = false := by
  simp [dissentRoute, h]

inductive Kind where
  | ordinary | entrusted | unknown
  deriving Repr, DecidableEq

structure Request where
  actor : Nat
  resource : Nat
  purpose : Nat
  epoch : Nat
  now : Nat
  kind : Kind
  publicPurpose : Option Bool
  lawfulTerms : Option Bool
  conflictsAddressed : Option Bool
  deriving Repr

structure Grant where
  actor : Nat
  resource : Nat
  purpose : Nat
  epoch : Nat
  expires : Nat
  checked : Option Bool
  live : Option Bool
  deriving Repr

def grantOK (r : Request) (g : Grant) : Bool :=
  verified g.checked && verified g.live &&
  r.actor == g.actor && r.resource == g.resource &&
  r.purpose == g.purpose && r.epoch == g.epoch && decide (r.now ≤ g.expires)

def useScreen (r : Request) (g : Option Grant) : Bool :=
  verified r.lawfulTerms && verified r.conflictsAddressed &&
  (match r.kind with
   | .ordinary => true
   | .unknown => false
   | .entrusted => verified r.publicPurpose && (g.map (grantOK r)).getD false)

theorem privateConversionFails (r : Request) (g : Option Grant)
    (h : r.kind = .entrusted) (p : r.publicPurpose = some false) :
    useScreen r g = false := by
  simp [useScreen, h, p, verified]

def ethicalScreen (exitOK dissentOK useOK : Bool) (_benefit : Nat) : Bool :=
  exitOK && dissentOK && useOK

theorem noCompensation (d u : Bool) (benefit : Nat) :
    ethicalScreen false d u benefit = false := by
  rfl

theorem benefitInvariant (e d u : Bool) (a b : Nat) :
    ethicalScreen e d u a = ethicalScreen e d u b := by
  rfl

#print axioms firstShortfall
#print axioms noFutureCure
#print axioms missingRoster
#print axioms selfReviewFails
#print axioms lateReviewFails
#print axioms privateConversionFails
#print axioms noCompensation
#print axioms benefitInvariant
end Commonwealth.EffectiveExit
