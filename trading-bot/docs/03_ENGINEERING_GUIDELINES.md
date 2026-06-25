# AI Trading Platform - Engineering Guidelines

> **Version:** 1.0
> **Status:** Living Document
> **Applies To:** Every Engineer, AI Coding Assistant, and Contributor

---

# 1. Purpose

This document defines the engineering standards for the AI Trading Platform.

Its purpose is to ensure that every contribution—whether written by a human developer or an AI coding assistant—is consistent, maintainable, scalable, and production-ready.

This project is intended to evolve into an institutional-grade quantitative trading platform. Therefore, engineering quality is considered a core feature of the product.

Every pull request, every new module, and every refactoring effort must comply with these guidelines.

---

# 2. Engineering Philosophy

The project follows these engineering principles:

* Build for the next five years, not just the next feature.
* Optimize for readability before cleverness.
* Favor modularity over convenience.
* Eliminate duplication.
* Design for change.
* Keep components loosely coupled.
* Make systems observable.
* Make failures understandable.
* Prefer explicit behavior over hidden magic.

The platform should remain understandable even after years of development.

---

# 3. Definition of Good Code

Good code is:

* Easy to read.
* Easy to modify.
* Easy to test.
* Easy to debug.
* Easy to extend.
* Predictable.
* Well documented.

The best code is not the shortest code.

The best code is the code that another engineer can understand immediately.

---

# 4. Repository Structure

Every file must belong to a logical subsystem.

Example:

```text
app/
    collector/
    backtest/
    ml/
    optimizer/
    agents/
```

Never place unrelated code into an existing directory simply because it "works."

If a new responsibility emerges, discuss whether a new module should be introduced.

---

# 5. Single Responsibility Principle

Every module should have one clearly defined purpose.

Examples:

Collector downloads market data.

Feature Engineering creates features.

ML trains models.

Backtesting evaluates strategies.

Execution places orders.

A module should never perform multiple unrelated responsibilities.

---

# 6. Naming Conventions

Names should explain intent.

Bad:

```python
a
x
temp
data2
calc()
run()
```

Good:

```python
ema_gap

calculate_atr()

download_historical_candles()

train_trade_model()

generate_ml_features()
```

A reader should understand a function without opening it.

---

# 7. Function Design

Functions should:

* Perform one task.
* Have descriptive names.
* Minimize side effects.
* Return predictable outputs.

Avoid extremely large functions.

If a function becomes difficult to explain, split it.

---

# 8. Class Design

Use classes only when they model real concepts.

Good candidates:

FeatureEngine

TradeManager

RiskEngine

PortfolioManager

MarketRegimeDetector

Do not create classes simply to organize unrelated functions.

---

# 9. Configuration

Never hardcode values.

Avoid:

```python
threshold = 0.73
```

Instead:

```python
config.PROBABILITY_THRESHOLD
```

Configuration should eventually be stored in configuration files rather than scattered throughout the codebase.

---

# 10. Magic Numbers

Avoid unexplained constants.

Bad:

```python
if probability > 0.81:
```

Good:

```python
if probability > ENTRY_PROBABILITY_THRESHOLD:
```

Every important constant should have a descriptive name.

---

# 11. Error Handling

Never silently ignore errors.

Avoid:

```python
except:
    pass
```

Instead:

* Catch specific exceptions.
* Log meaningful information.
* Preserve stack traces when appropriate.

Unexpected failures should be easy to diagnose.

---

# 12. Logging

Every major module should produce useful logs.

Log:

Data downloads.

Model training.

Trade execution.

Failures.

Warnings.

Performance metrics.

Avoid excessive logging that obscures important information.

---

# 13. Documentation

Every major function should explain:

Purpose.

Inputs.

Outputs.

Assumptions.

Side effects.

Complex algorithms should include high-level explanations rather than line-by-line comments.

---

# 14. Comments

Comments should explain "why," not "what."

Bad:

```python
i = i + 1
# increment i
```

Good:

```python
# Skip incomplete candles because they may produce misleading indicators.
```

Code should explain what it does.

Comments explain why it exists.

---

# 15. Reusability

Never duplicate logic.

If similar code appears multiple times:

Extract it.

Reuse it.

Document it.

Shared functionality belongs in common modules.

---

# 16. Testing Philosophy

Every critical component should be testable independently.

Examples:

Indicator calculations.

Feature generation.

Risk calculations.

Trade execution logic.

Avoid tightly coupling business logic to external systems.

---

# 17. Performance

Optimize only after measuring.

Do not introduce unnecessary complexity for theoretical performance improvements.

When optimization is required:

Profile first.

Optimize second.

Verify third.

---

# 18. AI Coding Guidelines

AI-generated code must never be accepted without review.

Every AI contribution should be evaluated for:

Correctness.

Readability.

Architecture.

Performance.

Security.

Maintainability.

AI is an assistant, not an authority.

---

# 19. Code Review Checklist

Before accepting any new code, verify:

* Does it solve the intended problem?
* Is it understandable?
* Does it follow project architecture?
* Does it duplicate existing functionality?
* Is it configurable?
* Can it be tested?
* Does it introduce unnecessary complexity?
* Does it break existing behavior?
* Is it documented?

If the answer to any question is "No," revise the implementation.

---

# 20. Technical Debt

Technical debt should be recorded rather than ignored.

Temporary solutions must be clearly marked.

Every workaround should include:

Reason.

Impact.

Recommended long-term solution.

Technical debt should never become invisible.

---

# 21. Refactoring Philosophy

Refactoring is encouraged when it:

Reduces complexity.

Improves readability.

Improves modularity.

Removes duplication.

Improves testing.

Do not refactor solely for stylistic preferences.

---

# 22. AI Collaboration Principles

When using AI coding assistants:

Provide sufficient context.

Review generated code.

Challenge assumptions.

Ask for architectural reasoning.

Prefer explanations over blind code generation.

The objective is to build engineering knowledge, not merely produce source code.

---

# 23. Decision Framework

Before implementing any feature, ask:

Does this belong in the architecture?

Can it be reused?

Will another engineer understand it?

Can it scale?

Can it be tested?

Does it simplify or complicate the project?

If the feature increases complexity without proportional value, redesign it.

---

# 24. Engineering Culture

This project values:

Curiosity.

Experimentation.

Evidence.

Continuous improvement.

Constructive feedback.

Knowledge sharing.

Architecture over shortcuts.

We are not building code that merely works today.

We are building a platform that should remain understandable, extensible, and valuable years into the future.

Every contribution should move the project closer to that vision.
