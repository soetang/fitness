Feature: Validate context assignments
  As a project maintainer, I want to find gaps in the guidance available to agents.

  Rule: Each declared context needs at least one fitness function across the project
    Example: A context has been declared but never used
      Given the project declares the "python" context
      And the project declares the "review" context
      And "Use type hints" is assigned to the "python" context
      When I lint the project definitions
      Then lint fails with "No fitness functions assigned to context 'review'"

    Example: An assignment can live in a different file from its declaration
      Given the project declares the "review" context
      And another file assigns "Explain review decisions" to the "review" context
      When I lint the project definitions
      Then the definitions pass lint
