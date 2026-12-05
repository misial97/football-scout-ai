
# AI Football Scout - Project Guidelines

## Project context
AI-powered football scouting application.

The application analyzes football players and employment/scouting-related data using AI and external data sources.

## Architecture
- Preserve the existing architecture unless there is a justified reason to change it.
- Keep business logic independent from Streamlit.
- Isolate external API integrations.
- Separate AI orchestration and prompt management from presentation.
- Keep data models and validation centralized.
- Avoid putting application logic directly into Streamlit pages.

## Development guidelines
- New features must respect existing module responsibilities.
- Reuse existing services and components.
- Validate external API responses.
- Handle AI provider errors explicitly.
- Keep prompts maintainable and easy to evolve.
- Avoid coupling the application to a single AI provider when unnecessary.

## Testing
- Add tests for new business logic.
- Mock external APIs and AI providers.
- Test invalid responses and API failures.
- Preserve existing application behavior.

## Dependencies
- Justify new dependencies.
- Keep dependency versions consistent with the project.
- Avoid unnecessary frameworks.

## Before completing a task
- Run relevant pytest tests.
- Run configured linting and type checks.
- Explain any checks that could not be executed.
- Summarize architectural decisions.
