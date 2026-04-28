import React from "react";

interface FormFieldProps {
  label: string;
  name: string;
  type?: string;
  value: any;
  onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => void;
  required?: boolean;
  placeholder?: string;
  options?: { value: string; label: string }[];
  error?: string;
  rows?: number;
}

export const FormField: React.FC<FormFieldProps> = ({
  label,
  name,
  type = "text",
  value,
  onChange,
  required = false,
  placeholder,
  options,
  error,
  rows = 3
}) => {
  const baseClasses = "w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue transition-colors";
  const errorClasses = error ? "border-red-500" : "border-gray-3";

  return (
    <div className="mb-4">
      <label htmlFor={name} className="block text-sm font-medium text-dark mb-1">
        {label} {required && <span className="text-red-500">*</span>}
      </label>
      
      {type === "textarea" ? (
        <textarea
          id={name}
          name={name}
          value={value || ""}
          onChange={onChange}
          required={required}
          placeholder={placeholder}
          rows={rows}
          className={`${baseClasses} ${errorClasses}`}
        />
      ) : type === "select" ? (
        <select
          id={name}
          name={name}
          value={value || ""}
          onChange={onChange}
          required={required}
          className={`${baseClasses} ${errorClasses}`}
        >
          <option value="">Select {label}</option>
          {options?.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      ) : type === "checkbox" ? (
        <div className="flex items-center">
          <input
            id={name}
            name={name}
            type="checkbox"
            checked={!!value}
            onChange={onChange}
            className="h-4 w-4 text-blue border-gray-3 rounded focus:ring-blue"
          />
          <span className="ml-2 text-sm text-dark-4">{placeholder || label}</span>
        </div>
      ) : (
        <input
          id={name}
          name={name}
          type={type}
          value={value || ""}
          onChange={onChange}
          required={required}
          placeholder={placeholder}
          className={`${baseClasses} ${errorClasses}`}
        />
      )}
      
      {error && <p className="mt-1 text-xs text-red-500">{error}</p>}
    </div>
  );
};

export const AdminForm: React.FC<{
  title: string;
  onSubmit: (e: React.FormEvent) => void;
  loading?: boolean;
  children: React.ReactNode;
  backUrl: string;
}> = ({ title, onSubmit, loading, children, backUrl }) => {
  return (
    <div className="max-w-4xl">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-3xl font-bold text-dark">{title}</h1>
        <button
          type="button"
          onClick={() => window.location.href = backUrl}
          className="px-4 py-2 border border-gray-3 rounded-lg text-dark hover:border-blue hover:text-blue transition-colors"
        >
          Cancel
        </button>
      </div>

      <div className="bg-white rounded-xl border border-gray-3 p-8 shadow-sm">
        <form onSubmit={onSubmit}>
          <div className="space-y-6">
            {children}
            
            <div className="pt-6 flex justify-end">
              <button
                type="submit"
                disabled={loading}
                className="px-8 py-3 bg-blue text-white rounded-lg hover:bg-blue-dark transition-colors disabled:opacity-50 font-semibold"
              >
                {loading ? "Saving..." : "Save Changes"}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};
