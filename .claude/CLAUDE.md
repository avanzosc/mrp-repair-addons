# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in
this repository.

## What this repository is

AvanzOSC's `mrp-repair-addons` repository for **Odoo 18.0**: a small, flat collection of
addons extending repair orders (`repair.order`), one per top-level directory, with no
shared Python package.

Manifests use `version` `18.0.x.y.z`, `author` including "AvanzOSC" and `license`
normally AGPL-3 (LGPL-3 in `repair_fee_menu` and `repair_fleet`). The `README.rst` at
the addon root is written by hand (no addon has OCA-style `readme/` fragments, so the
`oca-gen-addon-readme` hook does not generate it): edit it directly when the addon's
behaviour changes. Python files start with `# Copyright <year> <Name> - AvanzOSC` and
the AGPL-3 license line.

## External dependencies

- OCA: `repair_service` (repair).
- AvanzOSC: `stock_move_cost` and `stock_production_lot_fleet_vehicle` (odoo-addons),
  `crm_claim_links` (crm-addons).

## Architecture

- **Manufacturing from repairs**: `repair_mrp_create` creates a manufacturing order from
  the repair's `bom_id`, limited to bills of materials marked `eligible_in_repairs`.
  `repair_id` is set on `mrp.production` and is a stored related field on
  `mrp.workorder` and `mrp.workcenter.productivity`. To pass more values to the
  manufacturing order, extend `_prepare_production_values()`, as
  `repair_mrp_create_crm_claim_links` does with the claim. That addon is a bridge with
  `auto_install: True`.
- **Costs**: `repair_order_cost` adds the material cost (from the `cost` that
  `stock_move_cost` sets on the move lines) and the operations cost (from the OCA
  `repair.service` lines, using the product's standard price) to the repair order.
- **Unlocking**: `repair_order_unlock` allows the parts of a finished repair to be
  corrected. Unlocking moves the cancelled parts back to `confirmed`; locking again
  completes the parts with quantity, cancels the rest and updates the sale order lines.
- **Delivery address**: `repair_order_address` adds `address_id`, limited to the
  customer's contacts; `repair_order_address_domain` only removes that restriction.
- **Vehicles**: `repair_fleet` takes the vehicle from the repair's lot and, when the
  repair is finished, records the kilometres in the vehicle's odometer.

## Lint and format

CI runs pre-commit on every PR; locally it only runs on `git commit` after
`pre-commit install`. It follows the OCA setup (`.pre-commit-config.yaml`): ruff (lint
and format, config in `.ruff.toml`, py310, isort sections `odoo` / `odoo.addons`),
pylint-odoo (`.pylintrc` optional checks, `.pylintrc-mandatory` blocking), prettier with
the XML plugin, eslint, the OCA module and `.po` checks, and whool (generates each
addon's `pyproject.toml`).

```bash
pre-commit run --files <addon>/path/to/file.py   # lint specific files
pre-commit run --all-files                       # whole repo (slow)
```

If ruff-format or prettier rewrite files during `git commit`, the commit is aborted:
review the changes, `git add` them again and recommit. `en.po` files are forbidden;
translations go in `i18n/<lang>.po` plus the regenerated `i18n/<addon>.pot`.

## Tests

Tests are Odoo `TransactionCase` classes in `<addon>/tests/`, run through Odoo itself;
there is no standalone test runner. For addons without tests, installing or updating the
addon is still the minimum check, as it validates views and data:

```bash
# Install the addon with its tests in a scratch database
odoo -c <odoo.conf> -d <test_db> -i <addon> --test-enable --stop-after-init
# Single test class or method (Odoo test tags)
odoo -c <odoo.conf> -d <test_db> -u <addon> --test-tags /<addon>:TestClass.test_method --stop-after-init
```

The `addons_path` must include this repo, the OCA dependencies and the sibling AvanzOSC
repos. `odoo` is `odoo-bin` when running from a source checkout.

CI (`.github/workflows/test.yml`) runs against both Odoo and OCB 18.0 (`oca-ci` py3.10
containers) on PRs to `18.0*` and pushes to `18.0`, and **only tests the addons
changed** in the diff. `.github/scripts/ci_prepare_addons.py` resolves dependencies
(this repo → cloned sibling AvanzOSC repos → Odoo core → OCA wheels via pip), skips
addons whose dependencies cannot be found (Enterprise/private) and exports `TEST_ADDONS`
/ `DEP_ADDONS`. The run fails on any `ERROR` or `CRITICAL` line in the Odoo log, not
only on failing tests, so even an addon without tests gets an install check. To run it
for specific addons, use the workflow's manual `workflow_dispatch` with a
comma-separated `addons` list.

## Git conventions

- Work for one addon happens on a branch named `18.0-<addon>`, pushed to a personal
  fork; PRs target `18.0`.
- Commit subjects are `[TAG] <addon>: <summary>`, with `TAG` one of `ADD`, `IMP`, `FIX`,
  `MIG`, `REF`, and **no** `[18.0]` version prefix, even though older commits in the
  history use `[18.0][TAG]`. Use `ci` as the scope for workflow changes.
- PR titles **do** carry the target version: `[18.0][TAG] <addon>: <summary>`.
- When a change needs data migration, bump the manifest `version` and add
  `migrations/<version>/pre-migration.py` / `post-migration.py` (usually with
  `openupgradelib`, declared in `external_dependencies`, or plain SQL). Odoo only runs
  scripts for versions above the installed one.
