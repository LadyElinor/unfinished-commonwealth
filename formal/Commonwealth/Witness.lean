namespace Witness

/-- A new concern may be raised before the office issues any receipt. -/
def concern (intact risk : Bool) : Bool := !intact || risk

/-- An outstanding duty, permission to rely, and a historical missed deadline.
    A verified late remedy can end exposure without rewriting the clock. -/
def assess (prior intact independent risk safe restored reviewed late : Bool) :
    Bool × Bool × Bool :=
  let alarm := concern intact risk
  let due := !intact || (risk && !(independent && safe && restored))
  (due, prior && intact && independent && !due && (!alarm || reviewed), alarm && late)

theorem suppression (p i r s f v l : Bool) :
    (assess p false i r s f v l).2.1 = false := by simp [assess]

theorem lostBeforeReceipt (p i f v l : Bool) :
    (assess p false i false false f v l).1 = true := by simp [assess]

theorem noSelfClearance (p k r s f v l : Bool) :
    (assess p k false r s f v l).2.1 = false := by simp [assess]

theorem protectionDespiteRefusal (k i f v l : Bool) :
    (assess false k i true false f v l).1 = true := by simp [assess]

theorem noRevival (k i r s f v l : Bool) :
    (assess false k i r s f v l).2.1 = false := by simp [assess]

theorem noPaperRepair (p k i s v l : Bool) :
    (assess p k i true s false v l).1 = true := by simp [assess]

theorem pendingReview (p k i s f l : Bool) :
    (assess p k i true s f false l).2.1 = false := by simp [assess, concern]

theorem lateRemains (p k i s f v : Bool) :
    (assess p k i true s f v true).2.2 = true := by simp [assess, concern]

theorem protectionIndependentOfMerits (p q k i r s f v l : Bool) :
    (assess p k i r s f v l).1 = (assess q k i r s f v l).1 := rfl

def Preserved (outside officeCopy : Nat → Prop) : Prop :=
  ∀ n, outside n → officeCopy n

theorem omitted {outside officeCopy : Nat → Prop} {n : Nat}
    (receipt : outside n) (absent : ¬ officeCopy n) : ¬ Preserved outside officeCopy :=
  fun h => absent (h n receipt)

example : assess true true true true true true true true = (false, true, true) := by decide

end Witness
