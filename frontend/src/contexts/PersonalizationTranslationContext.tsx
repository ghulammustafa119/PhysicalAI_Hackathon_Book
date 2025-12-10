import React, { createContext, useContext, ReactNode, useEffect } from 'react';
import { usePersonalization } from '../hooks/usePersonalization';
import { useTranslation } from '../hooks/useTranslation';
import { Language } from '../components/LanguageSwitcher/LanguageSwitcher';

// Define the context type
interface PersonalizationTranslationContextType {
  // Personalization data and functions
  userProfile: any;
  userPreferences: any;
  userProgress: any;
  personalizedContent: any[];
  createUserProfile: (profileData: any) => Promise<void>;
  updateUserProfile: (profileData: any) => Promise<void>;
  updateUserPreferences: (preferences: any) => Promise<void>;
  updateUserProgress: (progress: any) => Promise<void>;
  getPersonalizedContent: () => Promise<void>;
  refreshUserData: () => Promise<void>;
  personalizationLoading: boolean;
  personalizationError: string | null;

  // Translation data and functions
  translate: (key: string, fallback?: string) => string;
  isLoading: boolean;
  translationError: string | null;
  refreshTranslation: (contentId: string, language: Language) => Promise<void>;

  // Combined functionality
  currentLanguage: Language;
  switchLanguage: (lang: Language) => void;
}

// Create the context
const PersonalizationTranslationContext = createContext<PersonalizationTranslationContextType | undefined>(undefined);

// Provider component
interface PersonalizationTranslationProviderProps {
  children: ReactNode;
}

export const PersonalizationTranslationProvider: React.FC<PersonalizationTranslationProviderProps> = ({ children }) => {
  // Use the personalization hook
  const {
    userProfile,
    userPreferences,
    userProgress,
    personalizedContent,
    createUserProfile,
    updateUserProfile,
    updateUserPreferences,
    updateUserProgress,
    getPersonalizedContent,
    refreshUserData,
    isLoading: personalizationLoading,
    error: personalizationError
  } = usePersonalization();

  // Use the translation hook
  const {
    translate,
    isLoading,
    error: translationError,
    refreshTranslation
  } = useTranslation();

  // Get current language from localStorage
  const currentLanguage = (localStorage.getItem('preferredLanguage') as Language) || 'en';

  // Function to switch language
  const switchLanguage = (lang: Language) => {
    localStorage.setItem('preferredLanguage', lang);
    // Trigger a storage event to notify other components
    window.dispatchEvent(new StorageEvent('storage', {
      key: 'preferredLanguage',
      newValue: lang
    }));
  };

  // Effect to sync language changes
  useEffect(() => {
    const handleStorageChange = () => {
      // This effect will run when language is changed elsewhere
    };

    window.addEventListener('storage', handleStorageChange);
    return () => {
      window.removeEventListener('storage', handleStorageChange);
    };
  }, []);

  // Combine all values into the context value
  const contextValue: PersonalizationTranslationContextType = {
    // Personalization values
    userProfile,
    userPreferences,
    userProgress,
    personalizedContent,
    createUserProfile,
    updateUserProfile,
    updateUserPreferences,
    updateUserProgress,
    getPersonalizedContent,
    refreshUserData,
    personalizationLoading,
    personalizationError,

    // Translation values
    translate,
    isLoading,
    translationError,
    refreshTranslation,

    // Combined functionality
    currentLanguage,
    switchLanguage
  };

  return (
    <PersonalizationTranslationContext.Provider value={contextValue}>
      {children}
    </PersonalizationTranslationContext.Provider>
  );
};

// Custom hook to use the context
export const usePersonalizationTranslation = (): PersonalizationTranslationContextType => {
  const context = useContext(PersonalizationTranslationContext);
  if (!context) {
    throw new Error('usePersonalizationTranslation must be used within a PersonalizationTranslationProvider');
  }
  return context;
};