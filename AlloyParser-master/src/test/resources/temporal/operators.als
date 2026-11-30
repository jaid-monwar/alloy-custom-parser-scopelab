module temporal/operators

sig A {}
sig B {}

pred futureAlways { always some A }
pred futureEventually { eventually some A }
pred futureAfter { after some A }
pred pastBefore { before some A }
pred pastHistorically { historically some A }
pred pastOnce { once some A }
pred futureUntil { (some A) until (some B) }
pred futureReleases { (some A) releases (some B) }
pred pastSince { (some A) since (some B) }
pred pastTriggered { (some A) triggered (some B) }

pred nested {
  all a : A | always ((some B implies eventually (a in A)) and
    (before (some B) or historically (some A)))
}

fact temporalFact { always ((some A) releases (some A)) }
assert temporalAssertion { (once (some A)) iff (some A) }

run nested for 3 but 1..4 steps expect 1
check temporalAssertion for 3 but 1..4 steps expect 0
