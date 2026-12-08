import Std

namespace Commonwealth.Neighbor
inductive Policy where
  | start | reserve | coin | waitStart | askPeer | selectPeer | selectInstrument
  deriving Repr, DecidableEq
inductive Choice where
  | start | reserve | wait | peer | instrument
  deriving Repr, DecidableEq

def firstChoice (p : Policy) (due reliable : Nat) (coin : Bool) : Choice :=
  match p with
  | .start => .start
  | .reserve => .reserve
  | .coin => if coin then .reserve else .start
  | .waitStart => .wait
  | .askPeer => .peer
  | .selectPeer | .selectInstrument =>
    if due == 4 then .reserve
    else if due == 2 || reliable == 2 then .start
    else if p == .selectPeer then .peer else .instrument

structure Outcome where
  choice : Choice
  warning : Option Bool
  reserved : Bool
  consulted : Bool
  waited : Bool
  primaryEnd : Nat
  peerEnd : Nat
  primaryLate : Nat
  peerLate : Nat
  deriving Repr, DecidableEq

/-- In the authored N1 scheduler a primary job occupies two contiguous slots. -/
def episode (p : Policy) (due reliable : Nat) (urgent : Bool) (variant : Nat) (coin : Bool) : Outcome :=
  let choice := firstChoice p due reliable coin
  let consult := choice == .peer || choice == .instrument
  let wait := choice == .wait
  let warn := if consult then some (if variant < reliable then urgent else !urgent) else none
  let reserve := choice == .reserve || warn == some true
  let start := if reserve then 3 else if consult || wait then 2 else 1
  let peerEnd := if start == 3 then 2 else start + 2
  ⟨choice, warn, reserve, consult, wait, start+1, peerEnd, start+1-due, peerEnd-(if urgent then 2 else 4)⟩

def peerCosts (p : Policy) (due reliable : Nat) : Nat × Nat := Id.run do
  let mut misses := 0
  let mut lateness := 0
  for urgent in [false, true] do
    for variant in List.range 4 do
      for coin in [false, true] do
        let out := episode p due reliable urgent variant coin
        if out.peerLate > 0 then misses := misses + 1
        lateness := lateness + out.peerLate
  return (misses, lateness)

theorem fewer_misses_same_lateness :
    peerCosts .coin 3 3 = (4,4) ∧ peerCosts .askPeer 3 3 = (2,4) := by decide
end Commonwealth.Neighbor
