# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class LoyaltyReport(models.AbstractModel):
    _name = 'report.customer_loyalty.loyalty_report_template'
    _description = 'Relatório de Pontos de Fidelidade'

    @api.model
    def _get_report_values(self, docids, data=None):
        """Prepara os dados para o relatório"""
        docs = self.env['customer.loyalty.wallet'].browse(docids)

        return {
            'doc_ids': docids,
            'doc_model': 'customer.loyalty.wallet',
            'docs': docs,
            'data': data,
        }
