import React, { useState, useEffect } from 'react';
import { usePersonalizationTranslation } from '../contexts/PersonalizationTranslationContext';

const Personalization = () => {
  const {
    userProfile,
    userPreferences,
    createUserProfile,
    updateUserProfile,
    updateUserPreferences,
    personalizationLoading,
    personalizationError
  } = usePersonalizationTranslation();

  const [formData, setFormData] = useState({
    preferred_language: 'en',
    software_background: false,
    hardware_background: false,
    background_type: 'software'
  });

  const [isEditing, setIsEditing] = useState(false);

  useEffect(() => {
    if (userProfile) {
      setFormData({
        preferred_language: userProfile.preferred_language || 'en',
        software_background: userProfile.software_background || false,
        hardware_background: userProfile.hardware_background || false,
        background_type: userProfile.background_type || 'software'
      });
    }
  }, [userProfile]);

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const profileData = {
      ...formData,
      email: userProfile?.email || 'user@example.com', // In a real app, email would come from auth
      username: userProfile?.username || 'user'
    };

    try {
      if (userProfile) {
        // Update existing profile
        await updateUserProfile(profileData);
      } else {
        // Create new profile
        await createUserProfile(profileData);
      }
      setIsEditing(false);
    } catch (error) {
      console.error('Error saving profile:', error);
    }
  };

  const handleEditClick = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    setIsEditing(false);
    // Reset form to current profile data
    if (userProfile) {
      setFormData({
        preferred_language: userProfile.preferred_language || 'en',
        software_background: userProfile.software_background || false,
        hardware_background: userProfile.hardware_background || false,
        background_type: userProfile.background_type || 'software'
      });
    }
  };

  if (personalizationLoading) {
    return <div className="personalization-component">Loading personalization settings...</div>;
  }

  if (personalizationError) {
    return <div className="personalization-component">Error loading personalization: {personalizationError}</div>;
  }

  return (
    <div className="personalization-component">
      <h3>Personalization Settings</h3>

      {userProfile ? (
        <div className="profile-display">
          <h4>Your Profile</h4>
          <p><strong>Preferred Language:</strong> {userProfile.preferred_language || 'en'}</p>
          <p><strong>Software Background:</strong> {userProfile.software_background ? 'Yes' : 'No'}</p>
          <p><strong>Hardware Background:</strong> {userProfile.hardware_background ? 'Yes' : 'No'}</p>
          <p><strong>Background Type:</strong> {userProfile.background_type || 'software'}</p>

          {!isEditing && (
            <button onClick={handleEditClick} className="edit-profile-btn">
              Edit Profile
            </button>
          )}
        </div>
      ) : (
        <p>No profile found. Create one below.</p>
      )}

      {isEditing && (
        <form onSubmit={handleSubmit} className="personalization-form">
          <h4>Edit Profile</h4>

          <div className="form-group">
            <label htmlFor="preferred_language">Preferred Language:</label>
            <select
              id="preferred_language"
              name="preferred_language"
              value={formData.preferred_language}
              onChange={handleInputChange}
            >
              <option value="en">English</option>
              <option value="ur">Urdu</option>
              <option value="es">Spanish</option>
              <option value="fr">French</option>
            </select>
          </div>

          <div className="form-group">
            <label>
              <input
                type="checkbox"
                name="software_background"
                checked={formData.software_background}
                onChange={handleInputChange}
              />
              Software Background
            </label>
          </div>

          <div className="form-group">
            <label>
              <input
                type="checkbox"
                name="hardware_background"
                checked={formData.hardware_background}
                onChange={handleInputChange}
              />
              Hardware Background
            </label>
          </div>

          <div className="form-group">
            <label htmlFor="background_type">Background Type:</label>
            <select
              id="background_type"
              name="background_type"
              value={formData.background_type}
              onChange={handleInputChange}
            >
              <option value="software">Software</option>
              <option value="hardware">Hardware</option>
              <option value="research">Research</option>
              <option value="education">Education</option>
            </select>
          </div>

          <div className="form-actions">
            <button type="submit" className="save-btn">Save</button>
            <button type="button" onClick={handleCancel} className="cancel-btn">Cancel</button>
          </div>
        </form>
      )}

      {!isEditing && !userProfile && (
        <button onClick={handleEditClick} className="create-profile-btn">
          Create Profile
        </button>
      )}
    </div>
  );
};

export default Personalization;