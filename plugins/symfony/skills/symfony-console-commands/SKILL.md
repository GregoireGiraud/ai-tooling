---
name: symfony-console-commands
description: "Create, move, or rename Symfony console commands following the cron / ops / oneShot layout, naming, and invokable syntax. Use when writing a Symfony command, a data backfill or repair command, reorganizing src/Command, renaming a scheduled command, or reviewing a Symfony command in a merge request."
---

# Symfony console commands

Symfony layout and syntax for the command categories defined by the `commands-catalog` skill
(`cron`, `ops`, `oneShot`). The category rules, the catalog in `docs/tech/commands.md`, and the
migration-versus-command choice live there; this skill adds where the code goes and how it is written.

Rules carry stable IDs (`SFC-xx`) so reviewers can cite them in merge request comments.

## Rules

### SFC-01: Layout is category first, domain optional

```text
src/Command/
├── Cron/[Domain/]XxxCommand.php
├── Ops/[Domain/]XxxCommand.php
└── OneShot/[Domain/]
    ├── FixXxxCommand.php          # simple one-shot: one file
    └── BackfillXxx/               # complex one-shot: one folder holding everything it needs
        ├── BackfillXxxCommand.php
        └── ...
```

Namespaces follow the folders (`App\Command\OneShot\Contact\BackfillXxx\`). Add a domain level
when a category holds enough commands to need grouping. Folder and class names describe the work,
never a ticket number.

### SFC-02: Names start with the category

Command names are `cron:[domain:]action`, `ops:[domain:]action`, `oneshot:[domain:]action`, in
kebab-case. `bin/console list oneshot` then shows the one-shot debt at a glance.

From Symfony 8.2, colon-separated names also resolve as
[sub-commands](https://symfony.com/blog/new-in-symfony-8-2-console-sub-commands): register names with
colons as usual, and write invocations with spaces in documentation, schedules, infrastructure
values, and release notes (`bin/console oneshot contact normalize-phone-numbers`). Running a category
alone (`bin/console oneshot`) lists its commands. Class-level `#[AsCommand]` command groups are
allowed and stay optional; one class per command remains the default.

### SFC-03: Invokable syntax from Symfony 7.4

On Symfony 7.4 and later, every new or touched command is an invokable class: `#[AsCommand]` on a
plain class with `__invoke()`, inputs declared as `#[Argument]` and `#[Option]` parameters, and
`SymfonyStyle` injected as a parameter. Commands below 7.4 keep extending `Command`.

```php
namespace App\Command\OneShot\Contact;

use Symfony\Component\Console\Attribute\AsCommand;
use Symfony\Component\Console\Attribute\Option;
use Symfony\Component\Console\Command\Command;
use Symfony\Component\Console\Style\SymfonyStyle;

#[AsCommand(name: 'oneshot:contact:normalize-phone-numbers', description: 'Normalize contact phone numbers to E.164')]
final class NormalizePhoneNumbersCommand
{
    public function __construct(
        private readonly ContactRepository $contacts,
    ) {
    }

    public function __invoke(SymfonyStyle $io, #[Option] bool $dryRun = false): int
    {
        // ...

        return Command::SUCCESS;
    }
}
```

### SFC-04: One-shots stay isolated

Applying `CMD-05` in Symfony:

- Code under `App\Command\OneShot\` is referenced by nothing outside it: no service, controller,
  listener, test helper, or config points into it.
- Queries, DTOs, and helpers a one-shot needs live in its folder (a private method or a dedicated
  query class), instead of new methods on shared repositories or services.
- A one-shot may call existing production services as they are.

Deleting the file or folder and its catalog row must leave the application compiling and its
tests green.

### SFC-05: One-shots are safe to rerun

A one-shot only touches rows that still need the change, so a second run (after a crash or by
mistake) is harmless. When it writes data, it offers `--dry-run` reporting what it would change.

### SFC-06: Renames move schedules in the same release

A `cron` command name is referenced outside the application (infrastructure-as-code values,
crontabs, schedulers, Makefiles). Renaming or recategorizing it updates every reference in the same
release, and the release note records the infrastructure change as a deployment step.

## Procedures

### Create a command

1. Pick the category and confirm a command beats a migration (`commands-catalog`, CMD-01 and CMD-06).
2. Place it (SFC-01), name it (SFC-02), write it in the project's syntax (SFC-03).
3. For a one-shot, keep its support code inside its location (SFC-04) and make it rerunnable (SFC-05).
4. Add the catalog row and any release note step (`commands-catalog`, CMD-04).

Done when the command runs, the catalog row is complete, and nothing outside a one-shot's location
references it.

### Move or rename existing commands

1. Read the Symfony version from `composer.json` or `composer.lock`.
2. For each command, find every reference to its current name: infrastructure-as-code repositories,
   schedulers, Makefiles, CI, docs, other commands.
3. Move the class to its category folder, rename it, and convert it to invokable syntax if the
   project is on 7.4 or later.
4. Update every reference found in step 2, in the same release (SFC-06).
5. Update the catalog and add the deployment steps to the release note.

Done when `bin/console list` shows only category-prefixed names and every reference found in
step 2 points to a new name.
