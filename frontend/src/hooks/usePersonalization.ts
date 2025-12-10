import { useState, useEffect } from 'react';

// Define types for personalization
export interface UserProfile {
  id: number;
  user_id: string;
  name?: string;
  email?: string;
  created_at: string;
  updated_at: string;
}

export interface UserPreference {
  id: number;
  user_id: string;
  learning_level: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  primary_language: 'en' | 'ur';
  interests: string[];
  learning_goals: string[];
  education_background: string[];
  preferred_learning_style: string[];
  time_commitment: number; // Hours per week (1-20)
  progress_tracking_enabled: boolean;
  notification_preferences: Record<string, any>;
  accessibility_needs?: string;
  created_at: string;
  updated_at: string;
}

export interface UserProgress {
  id: number;
  user_id: string;
  completed_chapters: string[];
  current_path?: string;
  last_accessed?: string;
  engagement_score: number; // 0-100
  created_at: string;
  updated_at: string;
}

export interface ContentMetadata {
  id: number;
  content_id: string;
  title: string;
  level: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  topics: string[];
  prerequisites: string[];
  language: 'en' | 'ur';
  learning_styles: string[];
  estimated_time?: number; // Minutes
  difficulty: number; // 1-5 scale
  target_audience: string[];
  created_at: string;
  updated_at: string;
}

export interface PersonalizedContent {
  id: number;
  content_id: string;
  title: string;
  level: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  topics: string[];
  prerequisites: string[];
  language: 'en' | 'ur';
  learning_styles: string[];
  estimated_time?: number;
  difficulty: number;
  target_audience: string[];
}

interface UsePersonalizationReturn {
  userProfile: UserProfile | null;
  userPreferences: UserPreference | null;
  userProgress: UserProgress | null;
  personalizedContent: PersonalizedContent[];
  isLoading: boolean;
  error: string | null;
  createUserProfile: (profileData: Omit<UserProfile, 'id' | 'created_at' | 'updated_at'>) => Promise<void>;
  updateUserProfile: (profileData: Partial<UserProfile>) => Promise<void>;
  updateUserPreferences: (preferences: Partial<UserPreference>) => Promise<void>;
  updateUserProgress: (progress: Partial<UserProgress>) => Promise<void>;
  getPersonalizedContent: () => Promise<void>;
  refreshUserData: () => Promise<void>;
}

const PERSONALIZATION_API_BASE = process.env.REACT_APP_PERSONALIZATION_API_URL || 'http://localhost:8000';

export const usePersonalization = (): UsePersonalizationReturn => {
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [userPreferences, setUserPreferences] = useState<UserPreference | null>(null);
  const [userProgress, setUserProgress] = useState<UserProgress | null>(null);
  const [personalizedContent, setPersonalizedContent] = useState<PersonalizedContent[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Get user ID from localStorage or other auth system
  const getUserId = (): string | null => {
    return localStorage.getItem('user_id');
  };

  // Fetch user profile
  const fetchUserProfile = async (userId: string): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/profiles/${userId}`);

      if (!response.ok) {
        if (response.status === 404) {
          // Profile doesn't exist, return null
          setUserProfile(null);
          return;
        }
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to fetch user profile: ${response.statusText}`);
      }

      const data = await response.json();
      setUserProfile(data);
    } catch (err) {
      console.error('Profile fetch error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch user preferences
  const fetchUserPreferences = async (userId: string): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/preferences/${userId}`);

      if (!response.ok) {
        if (response.status === 404) {
          // Preferences don't exist, return null
          setUserPreferences(null);
          return;
        }
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to fetch user preferences: ${response.statusText}`);
      }

      const data = await response.json();
      setUserPreferences(data);
    } catch (err) {
      console.error('Preferences fetch error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch user progress
  const fetchUserProgress = async (userId: string): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/progress/${userId}`);

      if (!response.ok) {
        if (response.status === 404) {
          // Progress doesn't exist, return null
          setUserProgress(null);
          return;
        }
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to fetch user progress: ${response.statusText}`);
      }

      const data = await response.json();
      setUserProgress(data);
    } catch (err) {
      console.error('Progress fetch error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch personalized content
  const fetchPersonalizedContent = async (): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const userId = getUserId();
      if (!userId) {
        throw new Error('User not authenticated');
      }

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/content/personalized?user_id=${userId}`);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to fetch personalized content: ${response.statusText}`);
      }

      const data = await response.json();
      setPersonalizedContent(data.personalized_content || []);
    } catch (err) {
      console.error('Personalized content fetch error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Create user profile
  const createUserProfile = async (profileData: Omit<UserProfile, 'id' | 'created_at' | 'updated_at'>): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/profiles`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(profileData),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to create user profile: ${response.statusText}`);
      }

      const data = await response.json();
      setUserProfile(data);

      // Set user ID in localStorage
      localStorage.setItem('user_id', data.user_id);
    } catch (err) {
      console.error('Profile creation error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Update user profile
  const updateUserProfile = async (profileData: Partial<UserProfile>): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const userId = getUserId();
      if (!userId) {
        throw new Error('User not authenticated');
      }

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/profiles/${userId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(profileData),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to update user profile: ${response.statusText}`);
      }

      const data = await response.json();
      setUserProfile(data);
    } catch (err) {
      console.error('Profile update error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Update user preferences
  const updateUserPreferences = async (preferences: Partial<UserPreference>): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const userId = getUserId();
      if (!userId) {
        throw new Error('User not authenticated');
      }

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/preferences/${userId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(preferences),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to update user preferences: ${response.statusText}`);
      }

      const data = await response.json();
      setUserPreferences(data);
    } catch (err) {
      console.error('Preferences update error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Update user progress
  const updateUserProgress = async (progress: Partial<UserProgress>): Promise<void> => {
    try {
      setIsLoading(true);
      setError(null);

      const userId = getUserId();
      if (!userId) {
        throw new Error('User not authenticated');
      }

      const response = await fetch(`${PERSONALIZATION_API_BASE}/personalization/api/user/progress/${userId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(progress),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || `Failed to update user progress: ${response.statusText}`);
      }

      const data = await response.json();
      setUserProgress(data);
    } catch (err) {
      console.error('Progress update error:', err);
      setError(err instanceof Error ? err.message : 'Unknown error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  // Refresh all user data
  const refreshUserData = async (): Promise<void> => {
    const userId = getUserId();
    if (userId) {
      await Promise.allSettled([
        fetchUserProfile(userId),
        fetchUserPreferences(userId),
        fetchUserProgress(userId)
      ]);
    }
  };

  // Load user data on mount
  useEffect(() => {
    const loadUserData = async () => {
      const userId = getUserId();
      if (userId) {
        await refreshUserData();
      }
    };

    loadUserData();
  }, []);

  // Load personalized content when user preferences change
  useEffect(() => {
    if (userPreferences) {
      fetchPersonalizedContent();
    }
  }, [userPreferences]);

  return {
    userProfile,
    userPreferences,
    userProgress,
    personalizedContent,
    isLoading,
    error,
    createUserProfile,
    updateUserProfile,
    updateUserPreferences,
    updateUserProgress,
    getPersonalizedContent: fetchPersonalizedContent,
    refreshUserData
  };
};