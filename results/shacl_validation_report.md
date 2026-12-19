# FloodAid-KR pySHACL Validation Summary

## Scenario S1: PASS (Conforms)
```
Validation Report
Conforms: True
```

## Scenario S2: PASS (Conforms)
```
Validation Report
Conforms: True
```

## Scenario S3: PASS (Conforms)
```
Validation Report
Conforms: True
```

## Scenario S4: PASS (Conforms)
```
Validation Report
Conforms: True
```

## Scenario S5: PASS (Conforms)
```
Validation Report
Conforms: True
```

## Scenario S6: FAIL (Violations Detected)
```
Validation Report
Conforms: False
Results (7):
Constraint Violation in MaxInclusiveConstraintComponent (http://www.w3.org/ns/shacl#MaxInclusiveConstraintComponent):
	Severity: sh:Violation
	Source Shape: [ sh:datatype xsd:decimal ; sh:maxCount Literal("1", datatype=xsd:integer) ; sh:maxInclusive Literal("1.0", datatype=xsd:decimal) ; sh:message Literal("fa:urgencyScore must be a decimal between 0.0 and 1.0.") ; sh:minInclusive Literal("0.0", datatype=xsd:decimal) ; sh:path fa:urgencyScore ]
	Focus Node: <http://example.org/floodaid/resource/Village/bad_negative_pop_village>
	Value Node: Literal("1.45", datatype=xsd:decimal)
	Result Path: fa:urgencyScore
	Message: fa:urgencyScore must be a decimal between 0.0 and 1.0.
Constraint Violation in MinCountConstraintComponent (http://www.w3.org/ns/shacl#MinCountConstraintComponent):
	Severity: sh:Violation
	Source Shape: [ sh:datatype xsd:decimal ; sh:maxCount Literal("1", datatype=xsd:integer) ; sh:message Literal("Every TransportLink must have a positive fa:travelTime.") ; sh:minCount Literal("1", datatype=xsd:integer) ; sh:minExclusive Literal("0.0", datatype=xsd:decimal) ; sh:path fa:travelTime ]
	Focus Node: <http://example.org/floodaid/resource/Road/bad_dangling_road_s6>
	Result Path: fa:travelTime
	Message: Every TransportLink must have a positive fa:travelTime.
Constraint Violation in MinCountConstraintComponent (http://www.w3.org/ns/shacl#MinCountConstraintComponent):
	Severity: sh:Violation
	Source Shape: [ sh:maxCount Literal("2", datatype=xsd:integer) ; sh:message Literal("Every Road or Bridge must connect exactly 2 Areas.") ; sh:minCount Literal("2", datatype=xsd:integer) ; sh:path fa:connects ]
	Focus Node: <http://example.org/floodaid/resource/Road/bad_dangling_road_s6>
	Result Path: fa:connects
	Message: Every Road or Bridge must connect exactly 2 Areas.
Constraint Violation in MinExclusiveConstraintComponent (http://www.w3.org/ns/shacl#MinExclusiveConstraintComponent):
	Severity: sh:Violation
	Source Shape: [ sh:datatype xsd:decimal ; sh:maxCount Literal("1", datatype=xsd:integer) ; sh:message Literal("Every TransportLink must have a positive fa:lengthKm.") ; sh:minCount Literal("1", datatype=xsd:integer) ; sh:minExclusive Literal("0.0", datatype=xsd:decimal) ; sh:path fa:lengthKm ]
	Focus Node: <http://example.org/floodaid/resource/Road/bad_dangling_road_s6>
	Value Node: Literal("-2.5", datatype=xsd:decimal)
	Result Path: fa:lengthKm
	Message: Every TransportLink must have a positive fa:lengthKm.
Constraint Violation in MinInclusiveConstraintComponent (http://www.w3.org/ns/shacl#MinInclusiveConstraintComponent):
	Severity: sh:Violation
	Source Shape: [ sh:datatype xsd:integer ; sh:maxCount Literal("1", datatype=xsd:integer) ; sh:message Literal("Every Area must have exactly one non-negative integer fa:population.") ; sh:minCount Literal("1", datatype=xsd:integer) ; sh:minInclusive Literal("0", datatype=xsd:integer) ; sh:path fa:population ]
	Focus Node: <http://example.org/floodaid/resource/Village/bad_negative_pop_village>
	Value Node: Literal("-500", datatype=xsd:integer)
	Result Path: fa:population
	Message: Every Area must have exactly one non-negative integer fa:population.
Constraint Violation in MinInclusiveConstraintComponent (http://www.w3.org/ns/shacl#MinInclusiveConstraintComponent):
	Severity: sh:Violation
	Source Shape: [ sh:datatype xsd:integer ; sh:maxCount Literal("1", datatype=xsd:integer) ; sh:message Literal("Shelter fa:occupancy must be a non-negative integer.") ; sh:minInclusive Literal("0", datatype=xsd:integer) ; sh:path fa:occupancy ]
	Focus Node: <http://example.org/floodaid/resource/Shelter/bad_shelter_hospital_s6>
	Value Node: Literal("-10", datatype=xsd:integer)
	Result Path: fa:occupancy
	Message: Shelter fa:occupancy must be a non-negative integer.
Constraint Violation in NotConstraintComponent (http://www.w3.org/ns/shacl#NotConstraintComponent):
	Severity: sh:Violation
	Source Shape: fa:ShelterShape
	Focus Node: <http://example.org/floodaid/resource/Shelter/bad_shelter_hospital_s6>
	Value Node: <http://example.org/floodaid/resource/Shelter/bad_shelter_hospital_s6>
	Message: Node <http://example.org/floodaid/resource/Shelter/bad_shelter_hospital_s6> must not conform to shape [ sh:class fa:Hospital ; sh:message Literal("A Shelter cannot simultaneously be typed as a Hospital (disjoint classes).") ]
```
