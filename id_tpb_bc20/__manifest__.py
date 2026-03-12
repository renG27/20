# -*- coding: utf-8 -*-
{
    'name': "Bea Cukai TPB BC 2.0",
    'summary': "Modul Pemberitahuan Pemasukan Barang (BC 2.0)",
    'description': """
        Modul Transaksi BC 2.0 (Pemasukan Barang dari TPB ke TPB).
        Fitur:
        - Input Dokumen BC 2.0
        - Generate JSON sesuai Schema CEISA 2.0
        - Kirim ke CEISA & Cek Status
        - Integrasi Stock (Incoming Shipment)
    """,
    'author': "MH",
    'category': 'Customs',
    'version': '0.1',

    # DEPENDENCY: Wajib ada id_tpb_base
    'depends': ['base', 'mail', 'stock', 'purchase', 'id_tpb_base'],

    'data': [
        'security/ir.model.access.csv',
        'data/tpb_document_type_data.xml',
        'views/tpb_bc20_barang_views.xml',
        'views/tpb_bc20_views.xml',
        'views/stock_picking_views.xml',

    ],
    
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}