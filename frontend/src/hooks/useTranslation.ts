import { useState, useEffect } from 'react';
import { Language } from '../components/LanguageSwitcher/LanguageSwitcher';

interface TranslationCache {
  [key: string]: string;
}

interface UseTranslationReturn {
  translate: (key: string, fallback?: string) => string;
  isLoading: boolean;
  error: string | null;
  refreshTranslation: (contentId: string, language: Language) => Promise<void>;
}

const TRANSLATION_API_BASE = process.env.REACT_APP_TRANSLATION_API_URL || 'http://localhost:8000';

export const useTranslation = (): UseTranslationReturn => {
  const [cache, setCache] = useState<TranslationCache>({});
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentLanguage, setCurrentLanguage] = useState<Language>('en');

  // Get current language from localStorage or default to 'en'
  useEffect(() => {
    const savedLanguage = localStorage.getItem('preferredLanguage') as Language | null;
    if (savedLanguage && (savedLanguage === 'en' || savedLanguage === 'ur')) {
      setCurrentLanguage(savedLanguage);
    }
  }, []);

  // Listen for language changes
  useEffect(() => {
    const handleStorageChange = () => {
      const savedLanguage = localStorage.getItem('preferredLanguage') as Language | null;
      if (savedLanguage && (savedLanguage === 'en' || savedLanguage === 'ur')) {
        setCurrentLanguage(savedLanguage);
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => {
      window.removeEventListener('storage', handleStorageChange);
    };
  }, []);

  const fetchTranslation = async (contentId: string, language: Language): Promise<string> => {
    try {
      setIsLoading(true);
      setError(null);

      // First check if we have it in cache
      const cacheKey = `${contentId}_${language}`;
      if (cache[cacheKey]) {
        return cache[cacheKey];
      }

      // Fetch from API
      const response = await fetch(`${TRANSLATION_API_BASE}/api/translations/${contentId}/${language}`);

      if (!response.ok) {
        if (response.status === 404) {
          // If Urdu translation not found, try English as fallback
          if (language === 'ur') {
            return await fetchTranslation(contentId, 'en');
          }
          const errorData = await response.json();
          throw new Error(errorData.message || `Translation not found for ${contentId} in ${language}`);
        }
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to fetch translation: ${response.statusText}`);
      }

      const data = await response.json();
      const translatedText = data.translated_content || data.original_content;

      // Update cache
      setCache(prev => ({
        ...prev,
        [cacheKey]: translatedText
      }));

      return translatedText;
    } catch (err) {
      console.error('Translation fetch error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
      // Return contentId as fallback if fetch fails
      return contentId;
    } finally {
      setIsLoading(false);
    }
  };

  const translate = (key: string, fallback?: string): string => {
    const cacheKey = `${key}_${currentLanguage}`;
    if (cache[cacheKey]) {
      return cache[cacheKey];
    }

    // If no translation in cache, return fallback or the key itself
    return fallback || key;
  };

  const refreshTranslation = async (contentId: string, language: Language): Promise<void> => {
    await fetchTranslation(contentId, language);
  };

  // Preload common translations when language changes
  useEffect(() => {
    const preloadCommonTranslations = async () => {
      const commonKeys = [
        'welcome_message',
        'home_title',
        'about_us',
        'contact',
        'learn_more',
        'get_started'
      ];

      for (const key of commonKeys) {
        await fetchTranslation(key, currentLanguage);
      }
    };

    preloadCommonTranslations();
  }, [currentLanguage]);

  return {
    translate,
    isLoading,
    error,
    refreshTranslation
  };
};