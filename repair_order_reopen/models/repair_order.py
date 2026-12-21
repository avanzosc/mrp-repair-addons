# Copyright 2026 Lucía Echeverría - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import Command, fields, models
from odoo.exceptions import UserError
from odoo.tools import float_is_zero


class RepairOrder(models.Model):
    _inherit = "repair.order"

    is_reopened = fields.Boolean(
        string="Reopened",
        readonly=True,
        copy=False,
        help="The repair order was reopened after being repaired.",
    )

    def action_repair_reopen(self):
        for repair in self:
            repair._check_repair_reopen()
        self.write({"state": "under_repair", "is_reopened": True})
        for repair in self:
            repair._revert_repaired_product_move()
            repair._restore_cancelled_parts()
        return True

    def _check_repair_reopen(self):
        self.ensure_one()
        if self.state != "done":
            raise UserError(
                self.env._(
                    "Only repaired repair orders can be reopened: %s", self.display_name
                )
            )
        if any(line.qty_invoiced for line in self.sudo().move_ids.sale_line_id):
            raise UserError(
                self.env._(
                    "The repair order %s cannot be reopened because its parts are "
                    "already invoiced. Delete the draft invoice or create a credit "
                    "note first.",
                    self.display_name,
                )
            )

    def _revert_repaired_product_move(self):
        """Undo the move of the repaired product: ending the repair again creates a
        new one, so keeping this one would duplicate it."""
        self.ensure_one()
        move = self.move_id
        if move.state != "done" or move.repair_id != self or move.picking_id:
            return
        move.move_line_ids.write({"consume_line_ids": [Command.clear()]})
        # Setting the quantity to 0 on a done move gives the stock back
        move.write({"quantity": 0})
        move.write({"state": "cancel"})
        self.move_id = False

    def _restore_cancelled_parts(self):
        """Parts without done quantity are cancelled when the repair ends, and a
        cancelled move cannot be edited. They are not reserved on purpose, so that
        the parts that were not used keep their quantity at 0."""
        self.ensure_one()
        parts = self.move_ids.filtered(lambda m: m.state == "cancel")
        parts.write({"state": "confirmed", "reservation_date": False, "picked": False})
        parts = parts.filtered("sale_line_id")
        parts._update_repair_sale_order_line()
        # Changing the quantity recomputes the price of the sale order line, so the
        # price of the part has to be set again, unless it was changed by hand.
        for part in parts:
            line = part.sale_line_id
            price = part._prepare_repair_so_line_vals().get("price_unit")
            # Read the price first: it triggers the pending recomputation, which
            # updates the technical price too.
            current_price = line.price_unit
            if price is not None and current_price == line.technical_price_unit:
                line.price_unit = price

    def action_repair_done(self):
        for repair in self.filtered("is_reopened"):
            repair._prepare_reopened_parts_to_done()
        return super().action_repair_done()

    def _prepare_reopened_parts_to_done(self):
        self.ensure_one()
        without_qty = self.move_ids.filtered(
            lambda m: float_is_zero(
                m.quantity, precision_rounding=m.product_uom.rounding
            )
        )
        # A done move cannot be cancelled with the standard method, but with the
        # quantity at 0 its stock has already been given back.
        done_without_qty = without_qty.filtered(lambda m: m.state == "done")
        done_without_qty._clean_repair_sale_order_line()
        done_without_qty.write({"state": "cancel"})
        # The standard marks all the parts as used only if none of them is. The parts
        # that were already done are always marked, so the new ones would be cancelled.
        pending = (self.move_ids - without_qty).filtered(
            lambda m: m.state not in ("done", "cancel")
        )
        if not any(pending.mapped("picked")):
            pending.write({"picked": True})
