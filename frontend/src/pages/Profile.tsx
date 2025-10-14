import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useNotification } from '../context/NotificationContext';
import authService from '../services/auth';

type TabType = 'personal' | 'settings' | 'security' | 'account';

const CURRENCIES = [
  { code: 'USD', name: 'US Dollar ($)' },
  { code: 'EUR', name: 'Euro (€)' },
  { code: 'GBP', name: 'British Pound (£)' },
  { code: 'CAD', name: 'Canadian Dollar (C$)' },
  { code: 'AUD', name: 'Australian Dollar (A$)' },
  { code: 'JPY', name: 'Japanese Yen (¥)' },
  { code: 'MXN', name: 'Mexican Peso ($)' },
  { code: 'BRL', name: 'Brazilian Real (R$)' },
];

const TIMEZONES = [
  'America/New_York',
  'America/Chicago',
  'America/Denver',
  'America/Los_Angeles',
  'America/Mexico_City',
  'America/Sao_Paulo',
  'Europe/London',
  'Europe/Paris',
  'Europe/Berlin',
  'Asia/Tokyo',
  'Asia/Shanghai',
  'Australia/Sydney',
];

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const { success, error: notifyError } = useNotification();
  const [activeTab, setActiveTab] = useState<TabType>('personal');
  const [isLoading, setIsLoading] = useState(false);

  // Personal Info State
  const [personalData, setPersonalData] = useState({
    full_name: user?.full_name || '',
    phone: user?.phone || '',
  });

  // Settings State
  const [settingsData, setSettingsData] = useState({
    currency: user?.currency || 'USD',
    timezone: user?.timezone || 'America/New_York',
  });

  // Security State
  const [securityData, setSecurityData] = useState({
    old_password: '',
    new_password: '',
    confirm_password: '',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  const handlePersonalSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setErrors({});

    try {
      // TODO: Implement API call to update personal info
      // await userService.updateProfile(personalData);
      await new Promise(resolve => setTimeout(resolve, 1000)); // Mock delay
      await refreshUser();
      success('Personal information updated successfully!');
    } catch (err: any) {
      notifyError(err.message || 'Failed to update personal information');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSettingsSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setErrors({});

    try {
      // TODO: Implement API call to update settings
      // await userService.updateSettings(settingsData);
      await new Promise(resolve => setTimeout(resolve, 1000)); // Mock delay
      await refreshUser();
      success('Settings updated successfully!');
    } catch (err: any) {
      notifyError(err.message || 'Failed to update settings');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSecuritySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setErrors({});

    // Validation
    const newErrors: Record<string, string> = {};
    if (!securityData.old_password) {
      newErrors.old_password = 'Current password is required';
    }
    if (!securityData.new_password) {
      newErrors.new_password = 'New password is required';
    } else if (securityData.new_password.length < 8) {
      newErrors.new_password = 'Password must be at least 8 characters';
    }
    if (securityData.new_password !== securityData.confirm_password) {
      newErrors.confirm_password = 'Passwords do not match';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      setIsLoading(false);
      return;
    }

    try {
      await authService.changePassword({
        old_password: securityData.old_password,
        new_password: securityData.new_password,
      });
      success('Password changed successfully!');
      setSecurityData({ old_password: '', new_password: '', confirm_password: '' });
    } catch (err: any) {
      notifyError(err.message || 'Failed to change password. Please check your current password.');
    } finally {
      setIsLoading(false);
    }
  };

  const tabs = [
    { id: 'personal' as TabType, name: 'Personal Info', icon: '👤' },
    { id: 'settings' as TabType, name: 'Settings', icon: '⚙️' },
    { id: 'security' as TabType, name: 'Security', icon: '🔒' },
    { id: 'account' as TabType, name: 'Account', icon: '📊' },
  ];

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  return (
    <div className="profile-container">
      {/* Header */}
      <div className="profile-header">
        <div className="profile-header-content">
          <div>
            <h1>Profile</h1>
            <p>Manage your account settings and preferences</p>
          </div>
          <Link to="/dashboard" className="btn-secondary">
            ← Back to Dashboard
          </Link>
        </div>
      </div>

      {/* Main Content */}
      <div className="profile-main">
        <div className="profile-layout">
          {/* Sidebar / Tabs */}
          <div className="profile-sidebar">
            <div className="profile-tabs">
              <nav className="tabs-nav">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => {
                      setActiveTab(tab.id);
                      setErrors({});
                    }}
                    className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
                  >
                    <span className="tab-icon">{tab.icon}</span>
                    <span className="tab-name">{tab.name}</span>
                  </button>
                ))}
              </nav>
            </div>
          </div>

          {/* Content Area */}
          <div className="profile-content">
            {/* Personal Info Tab */}
            {activeTab === 'personal' && (
              <div className="profile-card">
                <div className="card-header">
                  <h2>Personal Information</h2>
                </div>
                <form onSubmit={handlePersonalSubmit} className="profile-form">
                  <div className="form-group">
                    <label htmlFor="full-name" className="form-label">
                      Full Name <span className="required">*</span>
                    </label>
                    <input
                      id="full-name"
                      type="text"
                      required
                      className="input-field"
                      placeholder="John Doe"
                      value={personalData.full_name}
                      onChange={(e) =>
                        setPersonalData({ ...personalData, full_name: e.target.value })
                      }
                      disabled={isLoading}
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="email" className="form-label">
                      Email
                    </label>
                    <input
                      id="email"
                      type="email"
                      className="input-field"
                      value={user?.email || ''}
                      disabled
                    />
                    <p className="form-helper">Email cannot be changed</p>
                  </div>

                  <div className="form-group">
                    <label htmlFor="phone" className="form-label">
                      Phone
                    </label>
                    <input
                      id="phone"
                      type="tel"
                      className="input-field"
                      placeholder="+1 (555) 123-4567"
                      value={personalData.phone}
                      onChange={(e) =>
                        setPersonalData({ ...personalData, phone: e.target.value })
                      }
                      disabled={isLoading}
                    />
                  </div>

                  <div className="form-actions">
                    <button
                      type="submit"
                      className="btn-primary"
                      disabled={isLoading}
                    >
                      {isLoading ? 'Saving...' : 'Save Changes'}
                    </button>
                  </div>
                </form>
              </div>
            )}

            {/* Settings Tab */}
            {activeTab === 'settings' && (
              <div className="profile-card">
                <div className="card-header">
                  <h2>Preferences</h2>
                </div>
                <form onSubmit={handleSettingsSubmit} className="profile-form">
                  <div className="form-group">
                    <label htmlFor="currency" className="form-label">
                      Currency <span className="required">*</span>
                    </label>
                    <select
                      id="currency"
                      required
                      className="input-field"
                      value={settingsData.currency}
                      onChange={(e) =>
                        setSettingsData({ ...settingsData, currency: e.target.value })
                      }
                      disabled={isLoading}
                    >
                      {CURRENCIES.map((curr) => (
                        <option key={curr.code} value={curr.code}>
                          {curr.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label htmlFor="timezone" className="form-label">
                      Timezone <span className="required">*</span>
                    </label>
                    <select
                      id="timezone"
                      required
                      className="input-field"
                      value={settingsData.timezone}
                      onChange={(e) =>
                        setSettingsData({ ...settingsData, timezone: e.target.value })
                      }
                      disabled={isLoading}
                    >
                      {TIMEZONES.map((tz) => (
                        <option key={tz} value={tz}>
                          {tz}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-actions">
                    <button
                      type="submit"
                      className="btn-primary"
                      disabled={isLoading}
                    >
                      {isLoading ? 'Saving...' : 'Save Settings'}
                    </button>
                  </div>
                </form>
              </div>
            )}

            {/* Security Tab */}
            {activeTab === 'security' && (
              <div className="profile-card">
                <div className="card-header">
                  <h2>Change Password</h2>
                </div>
                <form onSubmit={handleSecuritySubmit} className="profile-form">
                  <div className="form-group">
                    <label htmlFor="current-password" className="form-label">
                      Current Password <span className="required">*</span>
                    </label>
                    <input
                      id="current-password"
                      type="password"
                      required
                      className={`input-field ${errors.old_password ? 'error' : ''}`}
                      placeholder="••••••••"
                      value={securityData.old_password}
                      onChange={(e) =>
                        setSecurityData({ ...securityData, old_password: e.target.value })
                      }
                      disabled={isLoading}
                    />
                    {errors.old_password && (
                      <p className="form-error">{errors.old_password}</p>
                    )}
                  </div>

                  <div className="form-group">
                    <label htmlFor="new-password" className="form-label">
                      New Password <span className="required">*</span>
                    </label>
                    <input
                      id="new-password"
                      type="password"
                      required
                      className={`input-field ${errors.new_password ? 'error' : ''}`}
                      placeholder="••••••••"
                      value={securityData.new_password}
                      onChange={(e) =>
                        setSecurityData({ ...securityData, new_password: e.target.value })
                      }
                      disabled={isLoading}
                    />
                    <p className="form-helper">At least 8 characters</p>
                    {errors.new_password && (
                      <p className="form-error">{errors.new_password}</p>
                    )}
                  </div>

                  <div className="form-group">
                    <label htmlFor="confirm-password" className="form-label">
                      Confirm New Password <span className="required">*</span>
                    </label>
                    <input
                      id="confirm-password"
                      type="password"
                      required
                      className={`input-field ${errors.confirm_password ? 'error' : ''}`}
                      placeholder="••••••••"
                      value={securityData.confirm_password}
                      onChange={(e) =>
                        setSecurityData({ ...securityData, confirm_password: e.target.value })
                      }
                      disabled={isLoading}
                    />
                    {errors.confirm_password && (
                      <p className="form-error">{errors.confirm_password}</p>
                    )}
                  </div>

                  <div className="form-actions">
                    <button
                      type="submit"
                      className="btn-primary"
                      disabled={isLoading}
                    >
                      {isLoading ? 'Changing...' : 'Change Password'}
                    </button>
                  </div>
                </form>
              </div>
            )}

            {/* Account Tab */}
            {activeTab === 'account' && (
              <div className="profile-account">
                <div className="profile-card">
                  <div className="card-header">
                    <h2>Account Information</h2>
                  </div>
                  <div className="account-info">
                    <div className="info-item">
                      <dt className="info-label">Account ID</dt>
                      <dd className="info-value">{user?.id}</dd>
                    </div>
                    <div className="info-item">
                      <dt className="info-label">Email</dt>
                      <dd className="info-value">{user?.email}</dd>
                    </div>
                    <div className="info-item">
                      <dt className="info-label">Email Status</dt>
                      <dd className="info-value">
                        {user?.is_verified ? (
                          <span className="status-badge verified">✓ Verified</span>
                        ) : (
                          <span className="status-badge unverified">⚠ Not Verified</span>
                        )}
                      </dd>
                    </div>
                    <div className="info-item">
                      <dt className="info-label">Account Status</dt>
                      <dd className="info-value">
                        {user?.is_active ? (
                          <span className="status-badge active">Active</span>
                        ) : (
                          <span className="status-badge inactive">Inactive</span>
                        )}
                      </dd>
                    </div>
                    <div className="info-item">
                      <dt className="info-label">Member Since</dt>
                      <dd className="info-value">
                        {user?.created_at && formatDate(user.created_at)}
                      </dd>
                    </div>
                    <div className="info-item">
                      <dt className="info-label">Last Updated</dt>
                      <dd className="info-value">
                        {user?.updated_at && formatDate(user.updated_at)}
                      </dd>
                    </div>
                  </div>
                </div>

                {/* Danger Zone */}
                <div className="profile-card danger-zone">
                  <div className="card-header">
                    <h2>Danger Zone</h2>
                  </div>
                  <div className="danger-content">
                    <h4>Delete Account</h4>
                    <p>
                      Once you delete your account, there is no going back. All your data will be permanently deleted.
                    </p>
                    <button
                      className="btn-danger"
                      onClick={() => alert('Account deletion would be implemented here')}
                    >
                      Delete My Account
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

