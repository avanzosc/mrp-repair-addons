# Copyright 2026 Lucía Echeverría - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import api, models


class StockMove(models.Model):
    _inherit = "stock.move"

    @api.depends("repair_id.is_locked")
    def _compute_is_locked(self):
        result = super()._compute_is_locked()
        for move in self.filtered(lambda m: m.repair_id and not m.picking_id):
            move.is_locked = move.repair_id.is_locked
        return result
