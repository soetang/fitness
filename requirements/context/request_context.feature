Feature: Get guidance for a named context
  As an agent about to work on a project, I want the guidance relevant to my task.

  Rule: Return only the rules assigned to the requested context
    Example: Preparing to edit Python rather than review a change
      Given the project declares the "python" context
      And the project declares the "review" context
      And The "use type hints" rule is assigned to the "python" context
      And The "Explain review decisions" rule is assigned to the "review" context
      When I ask for the "python" context
      Then I see the "use type hints" rule
      And I do not see the "Explain review decisions" rule

  Rule: Show each rule's title and any written guidance, even if another context is empty
    Example: Reading a written instruction alongside a title that stands on its own
      Given the project declares the "python" context
      And the project declares the "review" context
      And The "use type hints" rule is assigned to the "python" context
      And The "use type hints" rule has the guidance "Annotate public return types."
      And The "Prefer small modules" rule is assigned to the "python" context
      When I ask for the "python" context
      Then I see the "use type hints" rule
      And the "use type hints" rule shows the guidance "Annotate public return types."
      And I see the "Prefer small modules" rule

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
    Example: Asking for review guidance before any has been assigned
      Given the project declares the "review" context
      When I ask for the "review" context
      Then the request fails with "No fitness functions assigned to context 'review'"
