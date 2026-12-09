Feature: Validate context assignments
  As a project maintainer, I want to find gaps in the guidance available to agents.

  Rule: Each declared context needs at least one rule assigned to it somewhere in the project
    Example: A context has been declared but no rule is assigned to it
      Given the project declares the "python" context
      And the project declares the "review" context
      And The "use type hints" rule is assigned to the "python" context
      When I lint the project definitions
      Then lint fails with "No fitness functions assigned to context 'review'"

    Example: A rule can be assigned in a different file from the context declaration
      Given the project declares the "review" context
      And another file assigns the "Explain review decisions" rule to the "review" context
      When I lint the project definitions
      Then the definitions pass lint
