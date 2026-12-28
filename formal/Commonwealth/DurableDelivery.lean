import Std
set_option autoImplicit false

/- One fixed ledger, provider, key and action. A step models a serialized
   commit. Authority, binding and provider evidence are trusted inputs. -/
namespace DurableDelivery

inductive Phase where
  | reserved | unknown | fenced | delivered | repaired | disputed
  deriving DecidableEq, Repr
open Phase

structure Ticket where
  owner : Nat
  revision : Nat
  attempt : Nat
  phase : Phase
  deriving DecidableEq, Repr

def outstanding (p : Phase) : Bool := p != delivered && p != repaired

def reserve (slot : Option Ticket) (owner : Nat) (approved : Bool) : Option Ticket :=
  if approved && slot.isNone then some ⟨owner, 1, 0, reserved⟩ else slot

theorem first_commit_wins (a b : Nat) (grant : Bool) :
    reserve (reserve none a true) b grant = some ⟨a, 1, 0, reserved⟩ := by
  cases grant <;> rfl

def canStart (p : Phase) (fresh current bound : Bool) : Bool :=
  fresh && current && bound && (p == reserved || p == fenced)

def start (t : Ticket) (worker seen : Nat) (fresh bound : Bool) : Option Ticket :=
  if canStart t.phase fresh (worker == t.owner && seen == t.revision) bound then
    some { t with phase := unknown, revision := t.revision + 1, attempt := t.attempt + 1 }
  else none

theorem start_requires_authority {t u : Ticket} {w r : Nat} {a b : Bool}
    (h : start t w r a b = some u) :
    a = true ∧ b = true ∧ w = t.owner ∧ r = t.revision ∧
    (t.phase = reserved ∨ t.phase = fenced) ∧ u.phase = unknown ∧
    u.attempt = t.attempt + 1 ∧ u.revision = t.revision + 1 := by
  unfold start at h
  split at h
  · rename_i gate
    simp [canStart] at gate
    obtain ⟨⟨⟨ha, hw, hr⟩, hb⟩, hp⟩ := gate
    cases h
    exact ⟨ha, hb, hw, hr, hp, rfl, rfl, rfl⟩
  · contradiction

theorem no_second_worker {t u : Ticket} {w r : Nat} {a b : Bool}
    (h : start t w r a b = some u) (other seen : Nat) (grant bound : Bool) :
    start u other seen grant bound = none := by
  have hu := (start_requires_authority h).2.2.2.2.2.1
  simp [start, canStart, hu]

def transfer (t : Ticket) (next : Nat) (released accepted : Bool) : Option Ticket :=
  if outstanding t.phase && released && accepted && next != t.owner then
    some { t with owner := next, revision := t.revision + 1 }
  else none

theorem successor_keeps_debt {t u : Ticket} {n : Nat} {a b : Bool}
    (h : transfer t n a b = some u) :
    a = true ∧ b = true ∧ u.phase = t.phase ∧ u.attempt = t.attempt ∧
    u.owner = n ∧ start u t.owner t.revision true true = none := by
  unfold transfer at h
  split at h
  · rename_i gate
    simp [outstanding] at gate
    cases h
    simp [start, canStart, gate.1.2, gate.1.1.2]
  · contradiction

inductive Report where
  | delivery | fence | repair
  deriving DecidableEq

/-- Current attempt, independent and exact evidence only. A fence includes
    exclusion of both earlier effects and future arrival of this attempt. -/
def observe (p : Phase) (r : Report) (verified : Bool) : Phase :=
  if !verified then p else
  match p, r with
  | unknown, .delivery => delivered
  | unknown, .fence => fenced
  | fenced, .repair => repaired
  | delivered, .fence | delivered, .repair | fenced, .delivery | repaired, .delivery => disputed
  | _, _ => p

theorem no_repair_on_silence (v : Bool) : observe unknown .repair v = unknown := by
  cases v <;> rfl

theorem only_fenced_repair (p : Phase) (r : Report) (v : Bool)
    (openDuty : outstanding p = true) (h : observe p r v = repaired) :
    p = fenced ∧ r = .repair ∧ v = true := by
  cases p <;> cases r <;> cases v <;> simp_all [outstanding, observe]

theorem late_delivery_reopens :
    outstanding (observe (observe fenced .repair true) .delivery true) = true ∧
    canStart (observe repaired .delivery true) true true true = false := by decide

/-- Both crashes have committed a start. Local recovery sees no acknowledgment. -/
inductive Crash where | beforeProvider | afterEffect

def recover (t : Ticket) (_ : Crash) : Ticket := t

theorem no_local_decoder (t : Ticket) (judge : Ticket → Bool) :
    ¬ (judge (recover t .beforeProvider) = false ∧ judge (recover t .afterEffect) = true) := by
  simp [recover]

/-- Provider's durable high-water mark rejects every old packet, including
    delayed copies. An accepted packet consumes the stable key atomically.
    This is a conditional contract, independent of the local ledger. -/
def receive (floor count attempt : Nat) : Nat :=
  if attempt ≤ floor ∨ count ≠ 0 then count else count + 1

def network (floor : Nat) : Nat → List Nat → Nat
  | count, [] => count
  | count, a :: rest => network floor (receive floor count a) rest

theorem fence_excludes_delayed (floor count a : Nat) (old : a ≤ floor) :
    receive floor count a = count := by simp [receive, old]

theorem provider_bound (floor : Nat) (packets : List Nat) (count : Nat) (h : count ≤ 1) :
    network floor count packets ≤ 1 := by
  induction packets generalizing count with
  | nil => exact h
  | cons a rest ih =>
    apply ih
    unfold receive
    split <;> omega

/-- With neither exclusion nor key consumption, a delayed original and a
    retry both pass the provider's check. -/
def naive (floor count a : Nat) := if a ≤ floor then count else count + 1

theorem fence_boundary :
    naive 1 (naive 1 0 2) 1 = 1 ∧ naive 0 (naive 0 0 2) 1 = 2 := by decide

#print axioms provider_bound
#print axioms fence_excludes_delayed
#print axioms first_commit_wins
#print axioms start_requires_authority
#print axioms no_second_worker
#print axioms successor_keeps_debt
#print axioms no_repair_on_silence
#print axioms only_fenced_repair
#print axioms late_delivery_reopens
#print axioms no_local_decoder
#print axioms fence_boundary
end DurableDelivery
