import { useState } from 'react';

interface ColorPickerProps {
  value: string;
  onChange: (color: string) => void;
  disabled?: boolean;
}

const PRESET_COLORS = [
  '#EF4444', // Red
  '#F59E0B', // Amber
  '#10B981', // Green
  '#3B82F6', // Blue
  '#6366F1', // Indigo
  '#8B5CF6', // Purple
  '#EC4899', // Pink
  '#F97316', // Orange
  '#14B8A6', // Teal
  '#06B6D4', // Cyan
  '#84CC16', // Lime
  '#F43F5E', // Rose
  '#6B7280', // Gray
  '#0EA5E9', // Sky
  '#A855F7', // Violet
  '#D946EF', // Fuchsia
];

export default function ColorPicker({
  value,
  onChange,
  disabled = false,
}: ColorPickerProps) {
  const [customColor, setCustomColor] = useState(value);

  const handlePresetClick = (color: string) => {
    onChange(color);
    setCustomColor(color);
  };

  const handleCustomColorChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const color = e.target.value;
    setCustomColor(color);
    onChange(color);
  };

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Category Color
      </label>
      
      {/* Preset Colors */}
      <div className="grid grid-cols-8 gap-2 mb-4">
        {PRESET_COLORS.map((color) => (
          <button
            key={color}
            type="button"
            onClick={() => handlePresetClick(color)}
            disabled={disabled}
            className={`w-8 h-8 rounded-full border-2 transition-all ${
              value === color
                ? 'border-gray-900 scale-110'
                : 'border-gray-300 hover:scale-105'
            } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
            style={{ backgroundColor: color }}
            title={color}
          />
        ))}
      </div>

      {/* Custom Color Input */}
      <div className="flex items-center space-x-3">
        <div className="flex-1">
          <label htmlFor="custom-color" className="block text-xs text-gray-500 mb-1">
            Custom Color (Hex)
          </label>
          <input
            id="custom-color"
            type="text"
            value={customColor}
            onChange={handleCustomColorChange}
            disabled={disabled}
            placeholder="#000000"
            maxLength={7}
            className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm disabled:opacity-50"
          />
        </div>
        
        {/* Color Picker Input */}
        <div className="flex-shrink-0">
          <label htmlFor="color-input" className="block text-xs text-gray-500 mb-1">
            Pick
          </label>
          <input
            id="color-input"
            type="color"
            value={customColor}
            onChange={handleCustomColorChange}
            disabled={disabled}
            className="w-12 h-10 border border-gray-300 rounded-md cursor-pointer disabled:opacity-50"
          />
        </div>
      </div>

      {/* Preview */}
      <div className="mt-3 flex items-center space-x-2">
        <span className="text-xs text-gray-500">Preview:</span>
        <div
          className="w-20 h-8 rounded-md border border-gray-300"
          style={{ backgroundColor: value }}
        />
        <span className="text-xs font-mono text-gray-600">{value}</span>
      </div>
    </div>
  );
}

