Feature: Get guidance for a named context
  As an agent about to work on a project, I want the guidance relevant to my task.

  Rule: Return only the rules assigned to the requested context
    Scenario: Preparing to edit Python rather than review a change
      Given The "use type hints" rule is assigned to the "python" context
      And The "Explain review decisions" rule is assigned to the "review" context
      When I ask for the "python" context
      Then I see only the "use type hints" rule

  Rule: Show each rule's title and any written guidance
    Scenario: Reading the guidance for a rule
      Given The "use type hints" rule is assigned to the "python" context
      And The "use type hints" rule has the guidance "Annotate public return types."
      When I ask for the "python" context
      Then the "use type hints" rule shows the guidance "Annotate public return types."

    Scenario: Reading a rule that has no written guidance
      Given The "Prefer small modules" rule is assigned to the "python" context
      When I ask for the "python" context
      Then I see the "Prefer small modules" rule

  Rule: An empty context does not block requests for another context
    Scenario: Asking for Python guidance while review has no rules
      Given The "use type hints" rule is assigned to the "python" context
      And the "review" context has no assigned rules
      When I ask for the "python" context
      Then I see the "use type hints" rule

  Rule: A context name must match exactly
    Scenario Outline: Asking for an unrecognized name
      Given the project declares the "python" context
      When I ask for the "<name>" context
      Then the request fails with "Context '<name>' not found"

      Examples:
        | name   |
        | Python |
        | pyhton |

  Rule: Explain when a known context has no rules assigned
    Scenario: Asking for review guidance before any has been assigned
      Given the "review" context has no assigned rules
      When I ask for the "review" context
      Then the request fails with "No fitness functions assigned to context 'review'"

    Scenario: Each empty context is identified by name
      Given 100 projects that each declare between 1 and 3 contexts with no rules assigned
      When I request guidance for each context in each project
      Then every request fails with a message naming the context and saying it has no rules
