from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class EditPointsWizard(models.TransientModel):
    _name = 'customer.loyalty.wizard'
    _description = 'Wizard para Editar Pontos'

    wallet_id = fields.Many2one(
        'customer.loyalty.wallet',
        string='Carteira',
        required=True,
        readonly=True
    )
    current_points = fields.Integer(
        string='Pontos Atuais',
        readonly=True,
        help='Pontos atuais da carteira'
    )
    new_points = fields.Integer(
        string='Novos Pontos',
        required=True,
        help='Digite o novo valor total de pontos'
    )
    reason = fields.Char(
        string='Motivo da Alteração',
        required=True,
        default='Alteração manual de pontos',
        help='Descreva o motivo da alteração'
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'wallet_id' in fields_list and not res.get('wallet_id'):
            wallet_id = self.env.context.get('default_wallet_id')
            if wallet_id:
                res['wallet_id'] = wallet_id
        if 'current_points' in fields_list and not res.get('current_points'):
            current_points = self.env.context.get('default_current_points')
            if current_points:
                res['current_points'] = current_points
        return res

    def action_save_points(self):
        if not self.env.user.has_group('customer_loyalty.group_loyalty_card'):
            raise UserError(_('Você não tem permissão para editar pontos!'))

        if self.new_points < 0:
            raise ValidationError(_('Os pontos não podem ser negativos!'))

        old_points = self.current_points
        self.wallet_id.points = self.new_points

        if self.new_points != old_points:
            difference = self.new_points - old_points
            self.env['customer.loyalty.history'].create({
                'wallet_id': self.wallet_id.id,
                'points': difference,
                'description': f'{self.reason} (Editado manualmente de {old_points} para {self.new_points})',
            })

        self.wallet_id.partner_id.upgrade_level()

        return {
            'name': _('Carteira Editada'),
            'type': 'ir.actions.act_window',
            'res_model': 'customer.loyalty.wallet',
            'res_id': self.wallet_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
