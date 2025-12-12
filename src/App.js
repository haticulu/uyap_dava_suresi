import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [formData, setFormData] = useState({
    esasNo: '',
    yargitayBolumu: ''
  });

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [yargitayBolumleri, setYargitayBolumleri] = useState([]);

  useEffect(() => {
    const fetchYargitayBolumleri = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/uyap/yargitay-bolumleri');
        const data = await response.json();
        if (data.success) setYargitayBolumleri(data.data);
      } catch (error) {
        console.error('Yargıtay bölümleri yüklenemedi:', error);
      }
    };
    fetchYargitayBolumleri();
  }, []);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    if (error) setError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setResult(null);

    // Frontend validasyonu
    if (!formData.esasNo || !formData.yargitayBolumu) {
      setError('Esas numarası ve Yargıtay dairesi seçimi zorunludur.');
      return;
    }

    setLoading(true);

    try {
      const response = await fetch('http://localhost:5000/api/tahmin', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          esas_no: formData.esasNo,
          yargitay_bolumu: formData.yargitayBolumu
        })
      });

      const json = await response.json();
      if (json.success) {
        setResult({ success: true, ...json.data });
      } else {
        setError(json.error || 'Dosya bulunamadı veya hata oluştu');
      }
    } catch (err) {
      setError('Sunucuya bağlanılamadı!');
      console.error('API Hatası:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <h1>UYAP</h1>
          <p>Dava Süresi Tahmin Sistemi</p>
        </div>

        <div className="form-section">
          <form onSubmit={handleSubmit}>
            <div className="row">
              <div className="col">
                <div className="form-group">
                  <label>Yargıtay Dairesi</label>
                  <select
                    name="yargitayBolumu"
                    value={formData.yargitayBolumu}
                    onChange={handleInputChange}
                    className={formData.yargitayBolumu === '' ? 'select-placeholder' : ''}
                    required
                  >
                    <option value="">Daire seçiniz</option>
                    {yargitayBolumleri.map((bolum, index) => (
                      <option key={index} value={bolum}>{bolum}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="col">
                <div className="form-group">
                  <label>Esas Numarası</label>
                  <input
                    type="text"
                    name="esasNo"
                    value={formData.esasNo}
                    onChange={handleInputChange}
                    required
                    placeholder="Örn: 2025/1"
                    pattern="[0-9]{4}/[0-9]+"
                    style={{ fontStyle: 'normal' }}
                  />
                </div>
              </div>
            </div>


            <button type="submit" className="btn" disabled={loading}>
              {loading ? (
                <>
                  <span className="loading"></span> Tahmin Yapılıyor...
                </>
              ) : (
                'Tahmini Dava Süresi Hesaplama'
              )}
            </button>
          </form>

          {error && (
            <div className="error">
              {error}
            </div>
          )}

          {result && result.success && (
            <div className="result">
              <h2 style={{ fontSize: '1.8rem', marginBottom: '20px', textAlign: 'center' }}>Tahmin Sonucu: {result.tahminiSure || 'N/A'} Gün</h2>
              <div style={{
                marginTop: '20px',
                fontSize: '0.9rem',
                opacity: 0.9,
                display: 'grid',
                gridTemplateColumns: '1fr 1fr',
                gap: '10px',
                textAlign: 'left'
              }}>
                <p style={{ textAlign: 'left' }}><strong>Dosya:</strong> {result.esasNo}</p>
                <p style={{ textAlign: 'left', paddingLeft: '20px' }}><strong>Birim:</strong> {result.yargitayBolumu}</p>
                <p style={{ textAlign: 'left' }}><strong>Suç Türü:</strong> {result.sucTuru}</p>
                <p style={{ textAlign: 'left', paddingLeft: '20px' }}><strong>Tutuklu Sayısı:</strong> {result.tutukluSayisi}</p>
                <p style={{ textAlign: 'left' }}><strong>Sanık Sayısı:</strong> {result.sanikSayisi}</p>
                <p style={{ textAlign: 'left', paddingLeft: '20px' }}><strong>Dosya Koli:</strong> {result.dosyaKoli}</p>
                <p style={{ textAlign: 'left' }}><strong>Dosya Çuval:</strong> {result.dosyaCuval}</p>
                <p style={{ textAlign: 'left', paddingLeft: '20px' }}><strong>Öncelik:</strong> {result.oncelik}</p>
                <p style={{ textAlign: 'left' }}><strong>Duruşma Durumu:</strong> {result.durusmaDurumu}</p>
                <p style={{ textAlign: 'left', paddingLeft: '20px' }}><strong>Zorluk Seviyesi:</strong> {result.zorlukSeviyesi || ''}</p>
              </div>
            </div>
          )}

          <div className="info criteria-section">
            <h4>Nasıl Çalışır?</h4>
            <div style={{ marginTop: '15px' }}>
              <div style={{ marginBottom: '10px' }}>
                <span>• Sadece daire bilgisi ve esas numarası girin.</span>
              </div>
              <div style={{ marginBottom: '10px' }}>
                <span>• Sistem otomatik olarak dosya bilgilerini çeker.</span>
              </div>
              <div style={{ marginBottom: '10px' }}>
                <span>• Tahmini süre hesaplanır.</span>
              </div>
            </div>
          </div>

          <div className="criteria-section">
            <h4>Değerlendirme Kriterleri</h4>
            <div className="criteria-grid">
              <div className="criteria-item">
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Tutuklu Sayısı</strong>
                </div>
                <p className="criteria-desc">Tutuklu sayısı arttıkça dava süresi genellikle uzar.</p>
                <div className="criteria-examples">
                  <span className="example">• Tutuklu yok: Daha kısa sürer</span>
                  <span className="example">• 1-2 tutuklu: Standart süre</span>
                  <span className="example">• 5+ tutuklu: Daha uzun sürer</span>
                </div>
              </div>

              <div className="criteria-item">
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Sanık Sayısı</strong>
                </div>
                <p className="criteria-desc">Sanık sayısı arttıkça dava karmaşıklığı artar.</p>
                <div className="criteria-examples">
                  <span className="example">• 1-2 sanık: Standart süre</span>
                  <span className="example">• 5 sanık: Daha uzun sürer</span>
                  <span className="example">• 10+ sanık: Önemli artış görülür</span>
                </div>
              </div>

              <div className="criteria-item">
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Duruşma Durumu</strong>
                </div>
                <p className="criteria-desc">Duruşmalı davalar genellikle daha uzun sürer.</p>
              </div>

              <div className="criteria-item">
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Öncelik Durumu</strong>
                </div>
                <p className="criteria-desc">Öncelikli davalar genellikle daha hızlı sonuçlanır.</p>

              </div>

              <div className="criteria-item">
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Dosya Koli Sayısı</strong>
                </div>
                <p className="criteria-desc">Dosya boyutu arttıkça inceleme süresi artar.</p>
                <div className="criteria-examples">
                  <span className="example">• Koli yok: Daha kısa sürer</span>
                  <span className="example">• 1-5 koli: Standart süre</span>
                  <span className="example">• 5+ koli: Daha uzun sürer</span>
                </div>
              </div>

              <div className="criteria-item">
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Dosya Çuval Sayısı</strong>
                </div>
                <p className="criteria-desc">Büyük dosyalar genellikle daha uzun süre gerektirir.</p>
                <div className="criteria-examples">
                  <span className="example">• Çuval yok: Daha kısa sürer</span>
                  <span className="example">• 1-5 çuval: Standart süre</span>
                  <span className="example">• 5+ çuval: Önemli artış görülür</span>
                </div>
              </div>

              <div className="criteria-item" style={{ gridColumn: 'span 2' }}>
                <div className="criteria-header">
                  <strong><span className="red-dot">●</span> Suç Türü Zorluk Seviyesi</strong>
                </div>
                <p className="criteria-desc">Suç türü zorluk seviyesine göre dava süresi değişir (1-10 arası).</p>
                <div className="criteria-examples criteria-examples-grid">
                  <div>
                    <span className="example">• Hakaret (1): Hızlı</span><br />
                    <span className="example">• Tehdit (2): Hızlı</span><br />
                    <span className="example">• Dilekçe Hakkı Engellenmesi (3): Hızlı</span><br />
                    <span className="example">• Eğitim Engellenmesi (4): Orta</span><br />
                    <span className="example">• Taksirle Yaralama (5): Orta</span><br />
                    <span className="example">• Taksirle Öldürme (6): Orta</span><br />
                    <span className="example">• Kasten Yaralama (7): Zor</span>
                  </div>
                  <div>
                    <span className="example">• Bilişim Sistemine Girme (8): Zor</span><br />
                    <span className="example">• Suçu ve Suçluyu Övme (8): Zor</span><br />
                    <span className="example">• Kamu Görevi Terki (9): Çok Zor</span><br />
                    <span className="example">• Rüşvet (10): En Zor</span><br />
                    <span className="example">• İhaleye Fesat Karıştırma (10): En Zor</span><br />
                    <span className="example">• Kasten Öldürme (10): En Zor</span><br />
                    <span className="example">• Silahlı Örgüt (10): En Zor</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="criteria-note">
              Bu kriterler geçmiş verilerden analiz edilmiştir. Ortalama hata payı: ±27 gündür.
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;