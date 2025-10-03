# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class LoyaltyAddPointsWizard(models.TransientModel):
    _name = 'loyalty.add.points.wizard'
    _description = 'Wizard para Adicionar Pontos'

    partner_id = fields.Many2one('res.partner', string='Cliente', required=True)
    points = fields.Integer(string='Pontos', required=True, default=1)
    description = fields.Char(string='Motivo', required=True, default='Pontos adicionados manualmente')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'partner_id' in fields_list and not res.get('partner_id'):
            # Obter o ID do registro ativo se estiver sendo chamado de uma carteira
            active_id = self.env.context.get('active_id')
            if active_id and self.env.context.get('active_model') == 'customer.loyalty.wallet':
                wallet = self.env['customer.loyalty.wallet'].browse(active_id)
                res['partner_id'] = wallet.partner_id.id
        return res

    def add_points(self):
        """Adiciona pontos à carteira do cliente"""
        if self.points <= 0:
            raise ValidationError(_('A quantidade de pontos deve ser maior que zero!'))

        if not self.partner_id.loyalty_wallet_id:
            raise UserError(_('Cliente não possui carteira de pontos!'))

        # Verificar se o usuário tem permissão
        if not self.env.user.has_group('customer_loyalty.group_loyalty_card'):
            raise UserError(_('Você não tem permissão para alterar pontos!'))

        wallet = self.partner_id.loyalty_wallet_id[0]
        wallet.add_points(
            points=self.points,
            description=self.description
        )

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'customer.loyalty.wallet',
            'res_id': wallet.id,
            'view_mode': 'form',
            'target': 'current',
        }


class LoyaltyRemovePointsWizard(models.TransientModel):
    _name = 'loyalty.remove.points.wizard'
    _description = 'Wizard para Remover Pontos'

    partner_id = fields.Many2one('res.partner', string='Cliente', required=True)
    points = fields.Integer(string='Pontos', required=True, default=1)
    description = fields.Char(string='Motivo', required=True, default='Pontos removidos manualmente')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'partner_id' in fields_list and not res.get('partner_id'):
            # Obter o ID do registro ativo se estiver sendo chamado de uma carteira
            active_id = self.env.context.get('active_id')
            if active_id and self.env.context.get('active_model') == 'customer.loyalty.wallet':
                wallet = self.env['customer.loyalty.wallet'].browse(active_id)
                res['partner_id'] = wallet.partner_id.id
        return res

    @api.constrains('points')
    def _check_points(self):
        """Valida se a quantidade de pontos a remover não excede o saldo"""
        if self.points > self.partner_id.loyalty_points:
            raise ValidationError(_('Quantidade de pontos a remover excede o saldo disponível!'))

    def remove_points(self):
        """Remove pontos da carteira do cliente"""
        if self.points <= 0:
            raise ValidationError(_('A quantidade de pontos deve ser maior que zero!'))

        if not self.partner_id.loyalty_wallet_id:
            raise UserError(_('Cliente não possui carteira de pontos!'))

        # Verificar se o usuário tem permissão
        if not self.env.user.has_group('customer_loyalty.group_loyalty_card'):
            raise UserError(_('Você não tem permissão para alterar pontos!'))

        if self.points > self.partner_id.loyalty_points:
            raise ValidationError(_('Quantidade de pontos a remover excede o saldo disponível!'))

        wallet = self.partner_id.loyalty_wallet_id[0]
        wallet.remove_points(
            points=self.points,
            description=self.description
        )

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'customer.loyalty.wallet',
            'res_id': wallet.id,
            'view_mode': 'form',
            'target': 'current',
        }
