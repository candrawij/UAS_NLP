"use client";
import { useState } from "react";
import { adminUpdatePlace, type PlaceDetail } from "@/lib/api";

interface Props {
  place: PlaceDetail;
  password: string;
  onClose: () => void;
  onSuccess: (updated: PlaceDetail) => void;
}

export default function PlaceEditModal({ place, password, onClose, onSuccess }: Props) {
  const [formData, setFormData] = useState<Partial<PlaceDetail>>({
    gmaps_link: place.gmaps_link || "",
    photo_url: place.photo_url || "",
    whatsapp: place.whatsapp || "",
    website: place.website || "",
    facilities: [...(place.facilities || [])],
    price_items: place.price_items ? JSON.parse(JSON.stringify(place.price_items)) : [],
  });
  
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    
    // Clean up empty string lists and merge with original place to satisfy PlaceUpdateRequest schema
    const dataToSave = {
      ...place,
      ...formData,
      facilities: formData.facilities?.filter(f => f.trim() !== "") || []
    };
    
    try {
      const res = await adminUpdatePlace(place.nama_tempat, dataToSave, password);
      onSuccess(res.place);
    } catch (err: any) {
      setError(err.message || "Gagal menyimpan.");
    } finally {
      setLoading(false);
    }
  };

  const addFacility = () => {
    setFormData(prev => ({
      ...prev,
      facilities: [...(prev.facilities || []), ""]
    }));
  };

  const updateFacility = (index: number, value: string) => {
    const newFacs = [...(formData.facilities || [])];
    newFacs[index] = value;
    setFormData(prev => ({ ...prev, facilities: newFacs }));
  };

  const removeFacility = (index: number) => {
    const newFacs = [...(formData.facilities || [])];
    newFacs.splice(index, 1);
    setFormData(prev => ({ ...prev, facilities: newFacs }));
  };

  const addPrice = () => {
    setFormData(prev => ({
      ...prev,
      price_items: [...(prev.price_items || []), { item: "", harga: 0, kategori: "Umum" }]
    }));
  };

  const updatePrice = (index: number, field: string, value: any) => {
    const newPrices = [...(formData.price_items || [])];
    newPrices[index] = { ...newPrices[index], [field]: value };
    setFormData(prev => ({ ...prev, price_items: newPrices }));
  };

  const removePrice = (index: number) => {
    const newPrices = [...(formData.price_items || [])];
    newPrices.splice(index, 1);
    setFormData(prev => ({ ...prev, price_items: newPrices }));
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden">
        
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between bg-gray-50/50">
          <h2 className="font-heading font-bold text-lg text-gray-800">
            Edit Tempat: {place.nama_tempat}
          </h2>
          <button 
            onClick={onClose}
            className="p-2 hover:bg-gray-200 rounded-full transition-colors text-gray-500"
          >
            ✕
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {error && (
            <div className="mb-4 bg-red-50 text-red-600 p-4 rounded-xl text-sm border border-red-100">
              {error}
            </div>
          )}

          <form id="edit-form" onSubmit={handleSave} className="space-y-6">
            
            {/* Links & Info */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Google Maps URL</label>
                <input 
                  type="url" 
                  value={formData.gmaps_link || ""} 
                  onChange={(e) => setFormData(prev => ({...prev, gmaps_link: e.target.value}))}
                  className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:ring-2 focus:ring-forest-500"
                  placeholder="https://maps.app.goo.gl/..."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Photo URL</label>
                <input 
                  type="url" 
                  value={formData.photo_url || ""} 
                  onChange={(e) => setFormData(prev => ({...prev, photo_url: e.target.value}))}
                  className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:ring-2 focus:ring-forest-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">WhatsApp</label>
                <input 
                  type="text" 
                  value={formData.whatsapp || ""} 
                  onChange={(e) => setFormData(prev => ({...prev, whatsapp: e.target.value}))}
                  className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:ring-2 focus:ring-forest-500"
                  placeholder="081234..."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Website</label>
                <input 
                  type="url" 
                  value={formData.website || ""} 
                  onChange={(e) => setFormData(prev => ({...prev, website: e.target.value}))}
                  className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:ring-2 focus:ring-forest-500"
                />
              </div>
            </div>

            <hr className="border-gray-100" />

            {/* Facilities */}
            <div>
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-heading font-bold text-gray-800">Fasilitas</h3>
                <button type="button" onClick={addFacility} className="text-sm text-forest-600 hover:text-forest-800 font-medium">
                  + Tambah Fasilitas
                </button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {formData.facilities?.map((fac, i) => (
                  <div key={i} className="flex items-center gap-2">
                    <input 
                      type="text" 
                      value={fac}
                      onChange={(e) => updateFacility(i, e.target.value)}
                      className="flex-1 border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
                      placeholder="e.g. Toilet Bersih"
                    />
                    <button type="button" onClick={() => removeFacility(i)} className="text-red-500 hover:bg-red-50 p-1.5 rounded-lg">
                      ✕
                    </button>
                  </div>
                ))}
                {formData.facilities?.length === 0 && (
                  <p className="text-sm text-gray-400">Belum ada fasilitas.</p>
                )}
              </div>
            </div>

            <hr className="border-gray-100" />

            {/* Prices */}
            <div>
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-heading font-bold text-gray-800">Informasi Harga</h3>
                <button type="button" onClick={addPrice} className="text-sm text-forest-600 hover:text-forest-800 font-medium">
                  + Tambah Harga
                </button>
              </div>
              <div className="space-y-3">
                {formData.price_items?.map((item, i) => (
                  <div key={i} className="flex items-center gap-3 bg-gray-50 p-3 rounded-xl border border-gray-100">
                    <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-3">
                      <div>
                        <label className="block text-xs text-gray-500 mb-1">Item / Layanan</label>
                        <input 
                          type="text" 
                          value={item.item}
                          onChange={(e) => updatePrice(i, 'item', e.target.value)}
                          className="w-full border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
                          placeholder="e.g. Tiket Masuk"
                        />
                      </div>
                      <div>
                        <label className="block text-xs text-gray-500 mb-1">Harga (Rp)</label>
                        <input 
                          type="number" 
                          value={item.harga}
                          onChange={(e) => updatePrice(i, 'harga', parseInt(e.target.value) || 0)}
                          className="w-full border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
                        />
                      </div>
                      <div>
                        <label className="block text-xs text-gray-500 mb-1">Kategori</label>
                        <select 
                          value={item.kategori}
                          onChange={(e) => updatePrice(i, 'kategori', e.target.value)}
                          className="w-full border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
                        >
                          <option value="Umum">Umum</option>
                          <option value="Sewa Alat">Sewa Alat</option>
                          <option value="Parkir">Parkir</option>
                          <option value="Biaya Wajib">Biaya Wajib</option>
                          <option value="Makanan">Makanan</option>
                        </select>
                      </div>
                    </div>
                    <button type="button" onClick={() => removePrice(i)} className="text-red-500 hover:bg-red-100 p-2 rounded-lg mt-5">
                      ✕
                    </button>
                  </div>
                ))}
                {formData.price_items?.length === 0 && (
                  <p className="text-sm text-gray-400">Belum ada informasi harga.</p>
                )}
              </div>
            </div>

          </form>
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-gray-100 bg-gray-50 flex items-center justify-end gap-3">
          <button 
            type="button"
            onClick={onClose}
            className="px-5 py-2 text-sm font-medium text-gray-600 hover:bg-gray-200 rounded-xl transition-colors"
          >
            Batal
          </button>
          <button 
            type="submit"
            form="edit-form"
            disabled={loading}
            className="px-6 py-2 text-sm font-medium text-white bg-forest-600 hover:bg-forest-700 rounded-xl transition-colors disabled:opacity-50"
          >
            {loading ? "Menyimpan..." : "Simpan Perubahan"}
          </button>
        </div>
      </div>
    </div>
  );
}
