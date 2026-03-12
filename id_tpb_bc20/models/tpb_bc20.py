from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class BeacukaiBC20(models.Model):
    _name = 'tpb.bc20'
    _inherit = ['tpb.abstract.header', 'tpb.abstract.pernyataan']
    _description = 'Dokumen BC 2.0 (PIB - Impor Umum)'
    
    barang_ids = fields.One2many('tpb.bc20.barang', 'header_id', string="Barang")
    dokumen_ids = fields.One2many('tpb.bc20.dokumen', 'header_id', string="Dokumen")
    kemasan_ids = fields.One2many('tpb.bc20.kemasan', 'header_id', string="Kemasan")
    kontainer_ids = fields.One2many('tpb.bc20.kontainer', 'header_id', string="Kontainer")
    pengangkut_ids = fields.One2many('tpb.bc20.pengangkut', 'header_id', string="Pengangkut")

    jenis_tpb_asal_id = fields.Many2one('tpb.referensi', string="Jenis TPB Asal", required=False)
    
    # =========================================================
    # FIELD KHUSUS BC 2.0 (PIB)
    # =========================================================
    jenis_impor_id = fields.Many2one('tpb.referensi', string="Jenis Impor")
    cara_bayar_id = fields.Many2one('tpb.referensi', string="Cara Pembayaran", domain=[('kategori_index', '=', '5')])
    
    # Rute & Pelabuhan
    pelabuhan_muat_id = fields.Many2one('tpb.referensi', string="Pelabuhan Muat", domain=[('kategori_index', '=', '63')])
    pelabuhan_transit_id = fields.Many2one('tpb.referensi', string="Pelabuhan Transit", domain=[('kategori_index', '=', '63')])
    pelabuhan_tujuan_id = fields.Many2one('tpb.referensi', string="Pelabuhan Tujuan", domain=[('kategori_index', '=', '62')])
    tps_id = fields.Char(string="Tempat Penimbunan (TPS)")
    
    # Manifest BC 1.1
    tutup_pu = fields.Selection([('11', 'BC 1.1'), ('12', 'BC 1.2'), ('14', 'BC 1.4')], string="Tutup PU", default='11')
    nomor_bc11 = fields.Char(string="Nomor BC 1.1")
    tanggal_bc11 = fields.Date(string="Tanggal BC 1.1")
    pos_bc11 = fields.Char(string="Pos BC 1.1")
    subpos_bc11 = fields.Char(string="Subpos BC 1.1")
    tanggal_tiba = fields.Date(string="Perkiraan Tiba")

    # Nilai Impor & Kurs
    incoterm_id = fields.Many2one('tpb.referensi', string="Incoterm")
    valuta_id = fields.Many2one('tpb.referensi', string="Valuta", domain=[('kategori_index', '=', '51')])
    ndpbm = fields.Float('NDPBM', default=1.0)

    fob = fields.Float('FOB')
    freight = fields.Float('Freight')
    asuransi = fields.Float('Asuransi')
    kode_asuransi = fields.Selection([('LN', 'Luar Negeri'), ('DN', 'Dalam Negeri')], string="Bayar Asuransi", default='LN')
    biaya_tambahan = fields.Float('Biaya Tambahan')
    biaya_pengurang = fields.Float('Biaya Pengurang')
    
    # Voluntary Declaration
    flag_vd = fields.Selection([('Y', 'Ya'), ('T', 'Tidak')], string="Voluntary Declaration (VD)", default='T')
    vd = fields.Float('Nilai VD')

    # Nilai Terkalkulasi
    cif = fields.Float('CIF', compute='_compute_totals', store=True)
    bruto = fields.Float('Bruto (Kg)') 
    netto = fields.Float('Total Netto (Kg)', compute='_compute_totals', store=True)
    harga_penyerahan = fields.Float('Total Harga', compute='_compute_totals', store=True)

    picking_id = fields.Many2one('stock.picking', string='Penerimaan (WH-IN)', readonly=True, copy=False)

    # =========================================================
    # 2. FIELD ENTITAS (BC 2.0) - STRUKTUR BARU
    # =========================================================
    
    # --- 1. IMPORTIR ---
    importir_partner_id = fields.Many2one('res.partner', string="Kontak Importir")
    importir_jenis_identitas_id = fields.Many2one('tpb.referensi', string="Jenis Identitas", domain="[('kategori_index', '=', '16')]")
    importir_nomor_identitas = fields.Char('Nomor Identitas')
    importir_nitku = fields.Char('NITKU', size=22)
    importir_nama = fields.Char('Nama Importir')
    importir_alamat = fields.Text('Alamat Importir')
    importir_jenis_api = fields.Selection([('01', 'API-U (Umum)'), ('02', 'API-P (Produsen)')], string="Jenis API/NIB", default="01")
    importir_nomor_api_nib = fields.Char('Nomor API / NIB')
    importir_status = fields.Selection([('1', 'AEO'), ('2', 'MITA'), ('3', 'Lainnya')], string="Status Importir", default="3")

    @api.onchange('importir_partner_id')
    def _onchange_importir(self):
        if self.importir_partner_id:
            self.importir_nama = self.importir_partner_id.name
            alamat_parts = [self.importir_partner_id.street, self.importir_partner_id.street2, self.importir_partner_id.city]
            self.importir_alamat = ", ".join([str(p) for p in alamat_parts if p])
            if self.importir_partner_id.vat:
                clean_vat = ''.join(filter(str.isdigit, self.importir_partner_id.vat))
                self.importir_nomor_identitas = clean_vat
                kode_id = '5' if len(clean_vat) == 15 else ('0' if len(clean_vat) == 16 else False)
                if kode_id:
                    ref = self.env['tpb.referensi'].search([('kategori_index', '=', '16'), ('kode', '=', kode_id)], limit=1)
                    if ref: self.importir_jenis_identitas_id = ref.id

    # --- 2. PEMILIK BARANG ---
    pemilik_partner_id = fields.Many2one('res.partner', string="Kontak Pemilik")
    pemilik_jenis_identitas_id = fields.Many2one('tpb.referensi', string="Jenis Identitas", domain="[('kategori_index', '=', '16')]")
    pemilik_nomor_identitas = fields.Char('Nomor Identitas')
    pemilik_nitku = fields.Char('NITKU', size=22)
    pemilik_nama = fields.Char('Nama Pemilik')
    pemilik_alamat = fields.Text('Alamat Pemilik')
    pemilik_afiliasi_id = fields.Many2one('tpb.referensi', string="Status Afiliasi", domain="[('kategori_index', '=', '65')]")

    @api.onchange('pemilik_partner_id')
    def _onchange_pemilik(self):
        if self.pemilik_partner_id:
            self.pemilik_nama = self.pemilik_partner_id.name
            alamat_parts = [self.pemilik_partner_id.street, self.pemilik_partner_id.street2, self.pemilik_partner_id.city]
            self.pemilik_alamat = ", ".join([str(p) for p in alamat_parts if p])
            if self.pemilik_partner_id.vat:
                clean_vat = ''.join(filter(str.isdigit, self.pemilik_partner_id.vat))
                self.pemilik_nomor_identitas = clean_vat
                kode_id = '5' if len(clean_vat) == 15 else ('0' if len(clean_vat) == 16 else False)
                if kode_id:
                    ref = self.env['tpb.referensi'].search([('kategori_index', '=', '16'), ('kode', '=', kode_id)], limit=1)
                    if ref: self.pemilik_jenis_identitas_id = ref.id

    # --- 3. NPWP PEMUSATAN ---
    pemusatan_partner_id = fields.Many2one('res.partner', string="Kontak Pemusatan")
    pemusatan_nomor_identitas = fields.Char('Nomor Identitas')
    pemusatan_nitku = fields.Char('NITKU', size=22)
    pemusatan_nama = fields.Char('Nama Pemusatan')
    pemusatan_alamat = fields.Text('Alamat Pemusatan')

    @api.onchange('pemusatan_partner_id')
    def _onchange_pemusatan(self):
        if self.pemusatan_partner_id:
            self.pemusatan_nama = self.pemusatan_partner_id.name
            alamat_parts = [self.pemusatan_partner_id.street, self.pemusatan_partner_id.street2, self.pemusatan_partner_id.city]
            self.pemusatan_alamat = ", ".join([str(p) for p in alamat_parts if p])
            if self.pemusatan_partner_id.vat:
                clean_vat = ''.join(filter(str.isdigit, self.pemusatan_partner_id.vat))
                self.pemusatan_nomor_identitas = clean_vat

    # --- 4. PENGIRIM (SUPPLIER LUAR NEGERI) ---
    pengirim_partner_id = fields.Many2one('res.partner', string="Kontak Pengirim")
    pengirim_nama = fields.Char('Nama Pengirim')
    pengirim_alamat = fields.Text('Alamat Pengirim')
    pengirim_negara_id = fields.Many2one('tpb.referensi', string="Negara Pengirim", domain="[('kategori_index', '=', '38')]")

    @api.onchange('pengirim_partner_id')
    def _onchange_pengirim_master(self):
        if self.pengirim_partner_id:
            self.pengirim_nama = self.pengirim_partner_id.name
            alamat_parts = [self.pengirim_partner_id.street, self.pengirim_partner_id.street2, self.pengirim_partner_id.city]
            self.pengirim_alamat = ", ".join([str(p) for p in alamat_parts if p])
            if self.pengirim_partner_id.country_id:
                kode_negara = self.pengirim_partner_id.country_id.code
                ref = self.env['tpb.referensi'].search([('kategori_index', '=', '38'), ('code', '=', kode_negara)], limit=1)
                if ref: self.pengirim_negara_id = ref.id

    # --- 5. PENJUAL ---
    is_penjual_sama_dengan_pengirim = fields.Boolean('Salin Data Pengirim', default=True)
    penjual_partner_id = fields.Many2one('res.partner', string="Kontak Penjual")
    penjual_nama = fields.Char('Nama Penjual')
    penjual_alamat = fields.Text('Alamat Penjual')
    penjual_negara_id = fields.Many2one('tpb.referensi', string="Negara Penjual", domain="[('kategori_index', '=', '38')]")

    @api.onchange('pengirim_partner_id', 'pengirim_nama', 'pengirim_alamat', 'pengirim_negara_id', 'is_penjual_sama_dengan_pengirim')
    def _onchange_sync_penjual(self):
        if self.is_penjual_sama_dengan_pengirim:
            self.penjual_partner_id = self.pengirim_partner_id
            self.penjual_nama = self.pengirim_nama
            self.penjual_alamat = self.pengirim_alamat
            self.penjual_negara_id = self.pengirim_negara_id

    @api.onchange('penjual_partner_id')
    def _onchange_penjual_manual(self):
        if self.penjual_partner_id and not self.is_penjual_sama_dengan_pengirim:
            self.penjual_nama = self.penjual_partner_id.name
            alamat_parts = [self.penjual_partner_id.street, self.penjual_partner_id.street2, self.penjual_partner_id.city]
            self.penjual_alamat = ", ".join([str(p) for p in alamat_parts if p])
            if self.penjual_partner_id.country_id:
                kode_negara = self.penjual_partner_id.country_id.code
                ref = self.env['tpb.referensi'].search([('kategori_index', '=', '38'), ('code', '=', kode_negara)], limit=1)
                if ref: self.penjual_negara_id = ref.id

    # =========================================================
    # CORE LOGIC
    # =========================================================
    @api.depends('fob', 'freight', 'asuransi', 'barang_ids.netto', 'barang_ids.harga_penyerahan')
    def _compute_totals(self):
        for rec in self:
            rec.cif = rec.fob + rec.freight + rec.asuransi
            rec.netto = sum(rec.barang_ids.mapped('netto'))
            rec.harga_penyerahan = sum(rec.barang_ids.mapped('harga_penyerahan'))
            
    def _get_kode_dokumen(self):
        return "20"

    def _prepare_json_payload(self):
        self.ensure_one()
        tgl_aju = fields.Date.today().strftime('%Y-%m-%d')
        nomor_aju_bersih = self.nomor_aju.replace('-', '') if self.nomor_aju else ""

        # --- KONSTRUKSI ARRAY ENTITAS MANUAL BC 2.0 ---
        entitas_list = []
        seri_ent = 1
        
        # 1. Importir (Kode 1)
        entitas_list.append({
            "alamatEntitas": self.importir_alamat or "",
            "kodeEntitas": "1",
            "kodeJenisApi": self.importir_jenis_api or "01",
            "kodeJenisIdentitas": self.importir_jenis_identitas_id.code or "5",
            "kodeStatus": self.importir_status or "3",
            "namaEntitas": self.importir_nama or "",
            "nibEntitas": self.importir_nomor_api_nib or "",
            "nomorIdentitas": self.importir_nomor_identitas or "",
            "seriEntitas": seri_ent
        })
        seri_ent += 1

        # 2. Pemilik Barang (Kode 7)
        entitas_list.append({
            "alamatEntitas": self.pemilik_alamat or "",
            "kodeEntitas": "7",
            "kodeJenisIdentitas": self.pemilik_jenis_identitas_id.code or "5",
            "kodeStatus": "1", # Default
            "namaEntitas": self.pemilik_nama or "",
            "nomorIdentitas": self.pemilik_nomor_identitas or "",
            "nibEntitas": "",
            "seriEntitas": seri_ent
        })
        seri_ent += 1

        # 3. NPWP Pemusatan (Kode 4) - Opsional tapi kita kirim jika diisi
        if self.pemusatan_nomor_identitas:
            entitas_list.append({
                "alamatEntitas": self.pemusatan_alamat or "",
                "kodeEntitas": "4",
                "kodeJenisIdentitas": "5", # NPWP
                "namaEntitas": self.pemusatan_nama or "",
                "nomorIdentitas": self.pemusatan_nomor_identitas or "",
                "seriEntitas": seri_ent
            })
            seri_ent += 1

        # 4. Pengirim (Kode 9) - Supplier Luar Negeri
        entitas_list.append({
            "alamatEntitas": self.pengirim_alamat or "",
            "kodeEntitas": "9",
            "kodeJenisIdentitas": "6", # Lainnya/LN
            "kodeNegara": self.pengirim_negara_id.code or "",
            "namaEntitas": self.pengirim_nama or "",
            "nomorIdentitas": "",
            "seriEntitas": seri_ent
        })
        seri_ent += 1

        # 5. Penjual (Kode 10) - Supplier Luar Negeri
        entitas_list.append({
            "alamatEntitas": self.penjual_alamat or "",
            "kodeEntitas": "10",
            "kodeJenisIdentitas": "6", # Lainnya/LN
            "kodeNegara": self.penjual_negara_id.code or "",
            "namaEntitas": self.penjual_nama or "",
            "nomorIdentitas": "",
            "seriEntitas": seri_ent
        })

        # --- SORTING DOKUMEN ---
        dokumen_json = [d._get_data_json() for d in self.dokumen_ids]
        dokumen_json.sort(key=lambda x: 0 if str(x.get('kodeDokumen', '')).strip() == '380' else 1)

        payload = {
            "asalData": "S",
            "asuransi": self.asuransi or 0.0,
            "bruto": self.bruto or 0.0,
            "cif": self.cif or 0.0,
            "disclaimer": "1",
            "fob": self.fob or 0.0,
            "freight": self.freight or 0.0,
            "hargaPenyerahan": self.harga_penyerahan or 0.0,
            "idPengguna": self.env.user.login,
            "jabatanTtd": self.jabatan_ttd or "-",
            "jumlahKontainer": len(self.kontainer_ids),
            "kodeAsuransi": self.kode_asuransi or "LN",
            "kodeCaraBayar": self.cara_bayar_id.code or "",
            "kodeDokumen": "20",
            "kodeIncoterm": self.incoterm_id.code or "CIF",
            "kodeJenisImpor": self.jenis_impor_id.code or "1", 
            "kodeKantor": self.kantor_pabean_asal_id.code or "",
            "kodePelMuat": self.pelabuhan_muat_id.code or "",
            "kodePelTujuan": self.pelabuhan_tujuan_id.code or "",
            "kodeTps": self.tps_id or "-",
            "kodeTutupPu": self.tutup_pu or "11",
            "kodeValuta": self.valuta_id.code or "USD",
            "kotaTtd": self.kota_ttd or "-",
            "namaTtd": self.nama_ttd or "-",
            "ndpbm": self.ndpbm or 0.0,
            "netto": self.netto or 0.0,
            "nomorAju": nomor_aju_bersih,
            "nomorBc11": self.nomor_bc11 or "-",
            "posBc11": self.pos_bc11 or "-",
            "seri": 0,
            "subposBc11": self.subpos_bc11 or "-",
            "tanggalAju": tgl_aju,
            "tanggalBc11": self.tanggal_bc11.strftime('%Y-%m-%d') if self.tanggal_bc11 else tgl_aju,
            "tanggalTiba": self.tanggal_tiba.strftime('%Y-%m-%d') if self.tanggal_tiba else tgl_aju,
            "tanggalTtd": self.tanggal_ttd.strftime('%Y-%m-%d') if self.tanggal_ttd else tgl_aju,
            "biayaTambahan": self.biaya_tambahan or 0.0,
            "biayaPengurang": self.biaya_pengurang or 0.0,
            "flagVd": self.flag_vd or "T",
            "vd": self.vd or 0.0,
            
            "entitas": entitas_list,
            "barang": [b._get_data_json() for b in self.barang_ids],
            "dokumen": dokumen_json,
            "kemasan": [k._get_data_json() for k in self.kemasan_ids],
            "kontainer": [c._get_data_json() for c in self.kontainer_ids],
            "pengangkut": [p._get_data_json() for p in self.pengangkut_ids],
            
            "informasiKomponenBiaya": [{"jenisNilai": "1"}]
        }
        return payload

    def action_create_wh_in(self):
        """BC 2.0 = Impor = Incoming Shipment"""
        self.ensure_one()
        if self.picking_id: return

        # Gunakan field pengirim_partner_id
        partner = self.pengirim_partner_id
        
        if not partner:
            raise ValidationError("Partner Pengirim Luar Negeri belum ditentukan di Form Entitas.")

        picking_type = self.env['stock.picking.type'].search([
            ('code', '=', 'incoming'),
            ('warehouse_id.company_id', '=', self.env.company.id)
        ], limit=1)

        move_lines = []
        for barang in self.barang_ids:
            if not barang.product_id: continue
            move_vals = {
                'name': barang.uraian,
                'product_id': barang.product_id.id,
                'product_uom_qty': barang.jumlah_satuan,
                'product_uom': barang.satuan_id.id if barang.satuan_id else barang.product_id.uom_id.id, 
                'location_id': partner.property_stock_supplier.id or picking_type.default_location_src_id.id,
                'location_dest_id': picking_type.default_location_dest_id.id,
            }
            move_lines.append((0, 0, move_vals))

        picking = self.env['stock.picking'].create({
            'partner_id': partner.id,
            'picking_type_id': picking_type.id,
            'location_id': partner.property_stock_supplier.id or picking_type.default_location_src_id.id,
            'location_dest_id': picking_type.default_location_dest_id.id,
            'origin': self.nomor_aju,
            'tpb_bc20_id': self.id, 
            'move_ids_without_package': move_lines,
        })
        self.picking_id = picking.id

    def action_view_picking(self):
        self.ensure_one()
        if not self.picking_id: return
        return {
            'name': 'Penerimaan Barang (WH-IN)',
            'view_mode': 'form',
            'res_model': 'stock.picking',
            'res_id': self.picking_id.id,
            'type': 'ir.actions.act_window',
        }