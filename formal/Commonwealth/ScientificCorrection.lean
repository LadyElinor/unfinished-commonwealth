namespace ScientificCorrection

-- These flags reflect assessed evidence, not a grant of authority.
def reviewReady (ancestry reconsidered delivered challengeOpen : Bool) : Bool :=
  ancestry && reconsidered && delivered && !challengeOpen

def benefitReady (prior personOutcome harmsExamined independent : Bool) : Bool :=
  prior && personOutcome && harmsExamined && independent

theorem missingAncestry (r d c : Bool) : reviewReady false r d c = false := by
  simp [reviewReady]
theorem noReceipt (a r c : Bool) : reviewReady a r false c = false := by
  simp [reviewReady]
theorem liveChallenge (a r d : Bool) : reviewReady a r d true = false := by
  simp [reviewReady]
theorem noReconsideration (a d c : Bool) : reviewReady a false d c = false := by
  simp [reviewReady]
theorem surrogateOnly (p h i : Bool) : benefitReady p false h i = false := by
  simp [benefitReady]
theorem missingHarms (p o i : Bool) : benefitReady p o false i = false := by
  simp [benefitReady]

-- This is suitability for discrepancy review, not a misconduct finding.
def screeningReady (exactMatch bytesPreserved contextReviewed reproduced legitimate : Bool) : Bool :=
  exactMatch && bytesPreserved && contextReviewed && reproduced && !legitimate

theorem disclosedSimulation (m b c r : Bool) : screeningReady m b c r true = false := by
  simp [screeningReady]

theorem noOriginalBytes (m c r l : Bool) : screeningReady m false c r l = false := by
  simp [screeningReady]

theorem noContext (m b r l : Bool) : screeningReady m b false r l = false := by
  simp [screeningReady]

-- Paths follow material use, not citations or mere common membership.
inductive Affected (uses : α → α → Prop) (root : α) : α → Prop where
  | withdrawn : Affected uses root root
  | relay {a b : α} : Affected uses root a → uses a b → Affected uses root b

def Corrected (uses : α → α → Prop) (ready : α → Prop) (root : α) : Prop :=
  ∀ node, Affected uses root node → ready node

theorem correctionReachesTwoHops {uses : α → α → Prop} {ready : α → Prop}
    {root child grandchild : α} (closed : Corrected uses ready root)
    (first : uses root child) (second : uses child grandchild) : ready grandchild :=
  closed grandchild (.relay (.relay .withdrawn first) second)

theorem unrepairedUseBlocksClosure {uses : α → α → Prop} {ready : α → Prop}
    {root child : α} (path : Affected uses root child) (missing : ¬ ready child) :
    ¬ Corrected uses ready root :=
  fun closed => missing (closed child path)

#print axioms correctionReachesTwoHops
#print axioms unrepairedUseBlocksClosure
end ScientificCorrection
