from flask import Flask, request, jsonify
import joblib
import numpy as np
import pandas as pd

app = Flask(__name__)

try:
    from flask_cors import CORS
    CORS(app, origins=['http://localhost:3000', 'http://127.0.0.1:3000'])
except:
    pass

try:
    # Model bir Pipeline olarak kaydedilmiş - içinde hem scaler hem de model var
    model = joblib.load('dava_suresi_modeli.pkl')
except:
    model = None

SUC_TURU_ZORLUK = {
    'Hakaret': 1,
    'Tehdit': 2,
    'Dilekçe Hakkının Kullanılmasının Engellenmesi': 3,
    'Eğitim ve Öğretimin Engellenmesi': 4,
    'Taksirle Yaralama': 5,
    'Taksirle Öldürme': 6,
    'Kasten Yaralama': 7,
    'Bilişim Sistemine Girme': 8,
    'Suçu ve Suçluyu Övme': 8,
    'Kamu Görevinin Terki ve Yapılmaması': 9,
    'Rüşvet': 10,
    'İhaleye Fesat Karıştırma': 10,
    'Kasten Öldürme': 10,
    'Silahlı Örgüt': 10
}

ONCELIK_MAP = {
    'Yok': 0,
    'Var': 1
}

DURUSMA_MAP = {
    'Yok': 0,
    'Var': 1
}

YARGITAY_BOLUM_MAP = {
    '1. Ceza Dairesi': 0,
    '2. Ceza Dairesi': 1,
    '3. Ceza Dairesi': 2,
    '4. Ceza Dairesi': 3,
    '5. Ceza Dairesi': 4,
    '6. Ceza Dairesi': 5,
    '7. Ceza Dairesi': 6,
    '8. Ceza Dairesi': 7,
    '9. Ceza Dairesi': 8,
    '10. Ceza Dairesi': 9,
    '11. Ceza Dairesi': 10,
    '12. Ceza Dairesi': 11,
    'Ceza Genel Kurulu': 12
}

# Yargıtay bölümleri standart liste - direkt YARGITAY_BOLUM_MAP'ten alıyoruz
YARGITAY_BOLUMLERI = list(YARGITAY_BOLUM_MAP.keys())

try:
    df_ref = pd.read_excel('yargitay_ceza_verisi.xlsx')

    df_ref['suc_turu_kod'] = df_ref['suc_turu'].map(SUC_TURU_ZORLUK)
    df_ref['yargitay_bolumu_kod'] = df_ref['yargitay_bolumu'].map(YARGITAY_BOLUM_MAP)
    df_ref['oncelik_kod'] = df_ref['oncelik'].map(ONCELIK_MAP)
    df_ref['durusma_durumu_kod'] = df_ref['durusma_durumu'].map(DURUSMA_MAP)
except Exception as e:
    pass

@app.route('/')
def index():
    return jsonify({
        'message': 'UYAP Dava Süresi Tahmin API',
        'endpoints': {
            '/api/tahmin': 'POST - Dava süresi tahmini yap'
        },
        'status': 'API çalışıyor'
    })

@app.route('/api/uyap/yargitay-bolumleri', methods=['GET'])
def api_yargitay_bolumleri():
    return jsonify({
        'success': True,
        'data': YARGITAY_BOLUMLERI
    })

@app.route('/api/tahmin', methods=['POST'])
def api_tahmin():
    try:
        payload = request.get_json() or {}

        esas_no = (payload.get('esas_no') or '').strip()
        yargitay_bolumu = payload.get('yargitay_bolumu')

        df = pd.read_excel('sonuclanmamis_ceza_dosyalari.xlsx')
        dosya = df[(df['dosya_esas_no'] == esas_no) & (df['yargitay_bolumu'] == yargitay_bolumu)]

        if dosya.empty:
            return jsonify({
                'success': False,
                'error': f"'{esas_no}' esas numaralı dosya '{yargitay_bolumu}' bölümünde bulunamadı!"
            }), 404

        row = dosya.iloc[0]

        tutuklu_sayisi = int(row.get('tutuklu_sayisi', 0))
        sanik_sayisi = int(row.get('sanik_sayisi', 0))
        dosya_koli = int(row.get('dosya_koli', 0))
        dosya_cuval = int(row.get('dosya_cuval', 0))
        suc_turu = row.get('suc_turu', '')
        oncelik = row.get('oncelik', 'Yok')
        durusma_durumu = row.get('durusma_durumu', 'Yok')

        suc_turu_kod = SUC_TURU_ZORLUK.get(suc_turu, 1)
        yargitay_bolumu_kod = YARGITAY_BOLUM_MAP.get(yargitay_bolumu, 0)
        oncelik_kod = ONCELIK_MAP.get(oncelik, 0)
        durusma_durumu_kod = DURUSMA_MAP.get(durusma_durumu, 0)

        X = np.array([[
            tutuklu_sayisi,
            sanik_sayisi,
            dosya_koli,
            dosya_cuval,
            suc_turu_kod,
            yargitay_bolumu_kod,
            oncelik_kod,
            durusma_durumu_kod
        ]])

        if not model:
            return jsonify({'success': False, 'error': 'Model yüklenemedi!'}), 500

        # Model bir Pipeline - normalizasyon otomatik yapılır, direkt X'i veriyoruz
        tahmini_sure = int(model.predict(X)[0])
        zorluk_seviyesi = suc_turu_kod

        return jsonify({
            'success': True,
            'data': {
                'tahminiSure': tahmini_sure,
                'esasNo': esas_no,
                'yargitayBolumu': yargitay_bolumu,
                'sucTuru': suc_turu,
                'tutukluSayisi': tutuklu_sayisi,
                'sanikSayisi': sanik_sayisi,
                'dosyaKoli': dosya_koli,
                'dosyaCuval': dosya_cuval,
                'oncelik': oncelik,
                'durusmaDurumu': durusma_durumu,
                'zorlukSeviyesi': zorluk_seviyesi,
                'baslangicTarihi': row.get('baslangic_tarihi', 'Bilinmiyor')
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

