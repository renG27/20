from odoo import models, fields, api

# 1. BARANG
class TpbBc20Barang(models.Model):
    _name = 'tpb.bc20.barang'
    _inherit = 'tpb.abstract.barang'
    _description = 'Barang BC 2.0 (PIB)'

    header_id = fields.Many2one('tpb.bc20', string="Header BC 2.0", ondelete='cascade')
    
    kategori_barang_id = fields.Many2one('tpb.referensi', string="Kategori Barang")
    negara_asal_id = fields.Many2one('res.country', string="Negara Asal")

    def _get_data_json(self):
        return {
            "asuransi": 0.0,
            "bruto": self.header_id.bruto or 0.0, # Validasi PIB terkadang minta bruto di line
            "cif": self.nilai_cif or 0.0,
            "cifRupiah": 0.0,
            "diskon": 0.0,
            "fob": self.harga_penyerahan or 0.0,
            "freight": 0.0,
            "hargaEkspor": 0.0,
            "hargaPatokan": 0.0,
            "hargaPenyerahan": self.harga_penyerahan or 0.0,
            "hargaPerolehan": 0.0,
            "hargaSatuan": self.harga_penyerahan / (self.jumlah_satuan or 1), # Simulasi harga satuan
            "hjeCukai": 0.0,
            "isiPerKemasan": 0.0,
            "jumlahBahanBaku": 0,
            "jumlahDilekatkan": 0,
            "jumlahKemasan": 0.0,
            "jumlahPitaCukai": 0,
            "jumlahRealisasi": 0.0,
            "jumlahSatuan": self.jumlah_satuan or 0.0,
            "kapasitasSilinder": 0,
            "kodeJenisKemasan": "PK", 
            "kodeKondisiBarang": "2", # 2 = Baru (Standar Impor)
            "kodeNegaraAsal": self.negara_asal_id.code or "CN", 
            "kodeSatuanBarang": self.satuan_id.code or "",
            "merk": self.merk or "-",
            "ndpbm": self.header_id.ndpbm or 0.0,
            "netto": self.netto or 0.0,
            "nilaiBarang": self.harga_penyerahan or 0.0,
            "nilaiDanaSawit": 0.0,
            "nilaiDevisa": 0.0,
            "nilaiTambah": 0.0,
            "pernyataanLartas": "T", # T = Tidak Lartas (Default Aman)
            "persentaseImpor": 100.0,
            "posTarif": self.hs_code or "-",
            "saldoAkhir": 0.0,
            "saldoAwal": 0.0,
            "seriBarang": self.seri_barang,
            "seriBarangDokAsal": 0,
            "seriIjin": 0,
            "tahunPembuatan": 0,
            "tarifCukai": 0.0,
            "tipe": self.tipe or "-",
            "uraian": self.uraian or "-",
            "volume": self.volume or 0.0,
            
            # --- PENENTUAN NILAI PABEAN (WAJIB UNTUK PIB) ---
            "metodePenentuanNilai": "Metode 1", # Nilai Transaksi (Invoice)
            "alasanMetodePenentuanNilai": None, 
            "statementPerbedaanHarga": "T", 
            
            # DEFAULT ARRAY TARIF (Biaya Bayar dkk diset 0.0 untuk draft)
            "barangTarif": [
                {
                    "kodeJenisTarif": "1", "jumlahSatuan": self.jumlah_satuan or 0.0,
                    "kodeFasilitasTarif": "1", # 1 = Dibayar (Karena ini PIB umum)
                    "kodeJenisPungutan": "BM", 
                    "nilaiBayar": 0.0, "nilaiFasilitas": 0.0, "nilaiSudahDilunasi": 0.0, 
                    "seriBarang": self.seri_barang,
                    "tarif": 0.0, "tarifFasilitas": 0.0
                },
                {
                    "kodeJenisTarif": "1", "jumlahSatuan": self.jumlah_satuan or 0.0,
                    "kodeFasilitasTarif": "1", 
                    "kodeJenisPungutan": "PPN", 
                    "nilaiBayar": 0.0, "nilaiFasilitas": 0.0, "nilaiSudahDilunasi": 0.0, 
                    "seriBarang": self.seri_barang,
                    "tarif": 11.0, "tarifFasilitas": 0.0
                }
            ],
            
            # DUMMY VOLUNTARY DECLARATION (Sering diminta walau nihil)
            "barangVd": [
                 {
                     "kodeJenisVd": "1", # Contoh jenis VD
                     "nilaiBarangVd": 0.0
                 }
            ]
        }

# 2. DOKUMEN 
class TpbBc20Dokumen(models.Model):
    _name = 'tpb.bc20.dokumen'
    _inherit = 'tpb.abstract.dokumen'
    header_id = fields.Many2one('tpb.bc20', ondelete='cascade')

# 3. ENTITAS 
class TpbBc20Entitas(models.Model):
    _name = 'tpb.bc20.entitas'
    _inherit = 'tpb.abstract.entitas'
    header_id = fields.Many2one('tpb.bc20', ondelete='cascade')

# 4. KEMASAN 
class TpbBc20Kemasan(models.Model):
    _name = 'tpb.bc20.kemasan'
    _inherit = 'tpb.abstract.kemasan'
    header_id = fields.Many2one('tpb.bc20', ondelete='cascade')

# 5. KONTAINER 
class TpbBc20Kontainer(models.Model):
    _name = 'tpb.bc20.kontainer'
    _inherit = 'tpb.abstract.kontainer'
    header_id = fields.Many2one('tpb.bc20', ondelete='cascade')

# 6. PENGANGKUT (TAMBAHAN BENDERA NEGARA)
class TpbBc20Pengangkut(models.Model):
    _name = 'tpb.bc20.pengangkut'
    _inherit = 'tpb.abstract.pengangkut'
    header_id = fields.Many2one('tpb.bc20', ondelete='cascade')
    
    bendera_id = fields.Many2one('res.country', string="Bendera")

    def _get_data_json(self):
        return {
            "kodeBendera": self.bendera_id.code or "ID",
            "namaPengangkut": self.nama_sarana or "-",
            "nomorPengangkut": self.nomor_polisi or "-",
            "kodeCaraAngkut": self.cara_angkut_id.code or "1",
            "seriPengangkut": self.seri_pengangkut or 1
        }