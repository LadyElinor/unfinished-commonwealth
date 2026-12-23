namespace NonAppropriation

structure Case where
  dependent : Bool
  grateful : Bool
  mandate : Bool
  consent : Bool
  urgent : Bool
  necessary : Bool
  reviewed : Bool
  withinScope : Bool
  live : Bool
  conscienceFree : Bool
  safeExit : Bool
  duty : Bool
  delivered : Bool

def eligible (c : Case) : Bool :=
  c.mandate && c.withinScope && c.live && c.conscienceFree && c.safeExit &&
    (c.consent || (c.urgent && c.necessary && c.reviewed))

def outstanding (c : Case) : Bool := c.duty && !c.delivered

theorem noLeverage (c : Case) (d g : Bool) :
    eligible { c with dependent := d, grateful := g } = eligible c := rfl

theorem noEntitlement (c : Case) (h : c.mandate = false) :
    eligible c = false := by simp [eligible, h]

theorem refusal (c : Case) (h : c.consent = false) (a : eligible c = true) :
    c.urgent = true ∧ c.necessary = true ∧ c.reviewed = true := by
  simp [eligible, h, and_assoc] at a
  exact a.2.2.2.2.2

theorem surrender (c : Case) :
    eligible { c with mandate := false } = false ∧
    outstanding { c with mandate := false } = outstanding c :=
  ⟨noEntitlement _ rfl, rfl⟩

theorem noCaptivity (c : Case) (h : c.safeExit = false) :
    eligible c = false := by simp [eligible, h]

#print axioms noLeverage
#print axioms noEntitlement
#print axioms refusal
#print axioms surrender
#print axioms noCaptivity

end NonAppropriation
