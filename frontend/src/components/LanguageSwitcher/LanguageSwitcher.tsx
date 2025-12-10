import React, { useState, useEffect, createContext, useContext } from 'react';
import './LanguageSwitcher.css';

// Define available languages
export type Language = 'en' | 'ur';

// Create context for language management
interface LanguageContextType {
  currentLanguage: Language;
  switchLanguage: (lang: Language) => void;
  t: (key: string) => string; // Translation function
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

// Default translations for common UI elements
const defaultTranslations = {
  en: {
    languageSwitcher: 'Language',
    english: 'English',
    urdu: 'Urdu',
    toggleLanguage: 'Toggle Language'
  },
  ur: {
    languageSwitcher: 'زبان',
    english: 'انگریزی',
    urdu: 'اردو',
    toggleLanguage: 'زبان تبدیل کریں'
  }
};

// Language switcher component
export const LanguageSwitcher: React.FC = () => {
  const context = useContext(LanguageContext);

  if (!context) {
    throw new Error('LanguageSwitcher must be used within a LanguageProvider');
  }

  const { currentLanguage, switchLanguage } = context;

  const [isOpen, setIsOpen] = useState(false);

  const toggleDropdown = () => {
    setIsOpen(!isOpen);
  };

  const handleLanguageSelect = (lang: Language) => {
    switchLanguage(lang);
    setIsOpen(false);
  };

  // Determine the text direction based on language
  const isRTL = currentLanguage === 'ur';

  return (
    <div className={`language-switcher ${isRTL ? 'rtl' : 'ltr'}`} dir={isRTL ? 'rtl' : 'ltr'}>
      <button
        className="language-toggle-btn"
        onClick={toggleDropdown}
        aria-label={defaultTranslations[currentLanguage].toggleLanguage}
        aria-expanded={isOpen}
      >
        <span className="language-indicator">
          {currentLanguage === 'en' ? 'EN' : 'UR'}
        </span>
        <span className="language-label">
          {defaultTranslations[currentLanguage].languageSwitcher}
        </span>
        <span className={`dropdown-arrow ${isOpen ? 'open' : ''}`}>▼</span>
      </button>

      {isOpen && (
        <div className="language-dropdown">
          <button
            className={`dropdown-item ${currentLanguage === 'en' ? 'active' : ''}`}
            onClick={() => handleLanguageSelect('en')}
            disabled={currentLanguage === 'en'}
          >
            {defaultTranslations[currentLanguage].english} (EN)
          </button>
          <button
            className={`dropdown-item ${currentLanguage === 'ur' ? 'active' : ''}`}
            onClick={() => handleLanguageSelect('ur')}
            disabled={currentLanguage === 'ur'}
          >
            {defaultTranslations[currentLanguage].urdu} (UR)
          </button>
        </div>
      )}
    </div>
  );
};

// Language provider component
export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [currentLanguage, setCurrentLanguage] = useState<Language>('en');

  // Load language preference from localStorage on initial load
  useEffect(() => {
    const savedLanguage = localStorage.getItem('preferredLanguage') as Language | null;
    if (savedLanguage && (savedLanguage === 'en' || savedLanguage === 'ur')) {
      setCurrentLanguage(savedLanguage);
    }
  }, []);

  // Save language preference to localStorage when it changes
  useEffect(() => {
    localStorage.setItem('preferredLanguage', currentLanguage);

    // Update document direction for RTL languages
    document.documentElement.dir = currentLanguage === 'ur' ? 'rtl' : 'ltr';

    // Update document language attribute
    document.documentElement.lang = currentLanguage;
  }, [currentLanguage]);

  const switchLanguage = (lang: Language) => {
    setCurrentLanguage(lang);
  };

  // Simple translation function
  const t = (key: string): string => {
    return defaultTranslations[currentLanguage][key as keyof typeof defaultTranslations['en']] || key;
  };

  const contextValue: LanguageContextType = {
    currentLanguage,
    switchLanguage,
    t
  };

  return (
    <LanguageContext.Provider value={contextValue}>
      {children}
    </LanguageContext.Provider>
  );
};

// Custom hook to use language context
export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};