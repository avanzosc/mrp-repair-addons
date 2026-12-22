# Copyright 2026 Lucía Echeverría - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class RepairOrder(models.Model):
    _inherit = "repair.order"

    is_locked = fields.Boolean(
        string="Locked",
        default=True,
        copy=False,
        tracking=True,
        help="When the repair order is repaired, its parts can only be changed if it "
        "is unlocked.",
    )

    def action_toggle_is_locked(self):
        self.ensure_one()
        self.is_locked = not self.is_locked
        if self.is_locked:
            self._process_pending_parts()
        else:
            # The parts without done quantity were cancelled when the repair was ended.
            # They are marked as used so that the stock is not reserved automatically.
            self.move_ids.filtered(lambda m: m.state == "cancel").write(
                {"state": "confirmed", "picked": True}
            )
        return True

    def _process_pending_parts(self):
        """Same as when the repair is ended: the parts with done quantity are done and
        the other ones are cancelled."""
        parts = self.move_ids.filtered(lambda m: m.state not in ("done", "cancel"))
        parts.filtered("quantity").picked = True
        parts._action_done(cancel_backorder=True)
        # Cancelling a part sets its sale order line to 0
        for part in parts.filtered(lambda m: m.state == "done" and m.sale_line_id):
            line = part.sale_line_id
            vals = part._prepare_repair_so_line_vals()
            line.write(
                {
                    "product_uom_qty": vals["product_uom_qty"],
                    "price_unit": vals.get("price_unit", line.price_unit),
                }
            )
