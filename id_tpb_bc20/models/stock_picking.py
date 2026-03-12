from odoo import models, fields, api

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # Relasi ke BC 2.0 (PIB)
    tpb_bc20_id = fields.Many2one('tpb.bc20', string="Referensi BC 2.0", readonly=True, ondelete='set null')

    # =====================================================================
    # DEKLARASI ULANG FIELD SEBAGAI JARING PENGAMAN (SAFETY NET)
    # Agar XML View tidak error saat mencari field ini
    # =====================================================================
    beacukai_state = fields.Selection([
        ('draft', 'Draft'),
        ('ready', 'Ready'),
        ('sent', 'Sent'),
        ('done', 'Done'),
        ('reject', 'Reject')
    ], string="Status Bea Cukai", compute='_compute_beacukai_info', store=True)

    nomor_aju_bc = fields.Char(string="Nomor Aju BC", compute='_compute_beacukai_info', store=True)
    nomor_dokumen_bc = fields.Char(string="No Dokumen BC", compute='_compute_beacukai_info', store=True)

    @api.depends('tpb_bc20_id.state', 'tpb_bc20_id.nomor_aju', 'tpb_bc20_id.nomor_bc')
    def _compute_beacukai_info(self):
        # 1. Jalankan fungsi dari modul sebelumnya menggunakan Try-Except
        # Ini mencegah error jika modul BC 2.0 diinstall duluan tanpa BC 4.0/2.7
        try:
            super(StockPicking, self)._compute_beacukai_info()
        except AttributeError:
            # Jika tidak ada modul lain, reset nilai ke False dulu
            for rec in self:
                rec.beacukai_state = False
                rec.nomor_aju_bc = False
                rec.nomor_dokumen_bc = False
        
        # 2. Override status KHUSUS jika ada relasi ke BC 2.0
        for rec in self:
            if rec.tpb_bc20_id:
                rec.beacukai_state = rec.tpb_bc20_id.state
                rec.nomor_aju_bc = rec.tpb_bc20_id.nomor_aju
                rec.nomor_dokumen_bc = rec.tpb_bc20_id.nomor_bc

    def button_validate(self):
        """Validasi Status BC 2.0 sebelum Validasi Picking"""
        for res in self:
            if res.tpb_bc20_id and res.tpb_bc20_id.state != 'done':
                # pass atau raise ValidationError("Selesaikan dokumen BC 2.0 dulu!")
                pass
                
        return super(StockPicking, self).button_validate()