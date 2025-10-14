import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button, Card, Input } from '../components';
import authService from '../services/auth';
import { format } from 'date-fns';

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
  const [activeTab, setActiveTab] = useState<TabType>('personal');
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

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
    setMessage(null);
    setErrors({});

    try {
      // TODO: Implement API call to update personal info
      // await userService.updateProfile(personalData);
      await new Promise(resolve => setTimeout(resolve, 1000)); // Mock delay
      await refreshUser();
      setMessage({ type: 'success', text: 'Personal information updated successfully!' });
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to update personal information.' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSettingsSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setMessage(null);
    setErrors({});

    try {
      // TODO: Implement API call to update settings
      // await userService.updateSettings(settingsData);
      await new Promise(resolve => setTimeout(resolve, 1000)); // Mock delay
      await refreshUser();
      setMessage({ type: 'success', text: 'Settings updated successfully!' });
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to update settings.' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSecuritySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setMessage(null);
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
      setMessage({ type: 'success', text: 'Password changed successfully!' });
      setSecurityData({ old_password: '', new_password: '', confirm_password: '' });
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to change password. Please check your current password.' });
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

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Profile</h1>
              <p className="text-sm text-gray-500 mt-1">
                Manage your account settings and preferences
              </p>
            </div>
            <Link to="/dashboard">
              <Button variant="secondary">
                <svg
                  className="h-5 w-5 mr-2"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M10 19l-7-7m0 0l7-7m-7 7h18"
                  />
                </svg>
                Back to Dashboard
              </Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col lg:flex-row gap-6">
          {/* Sidebar / Tabs */}
          <div className="lg:w-64 flex-shrink-0">
            <Card className="sticky top-6">
              <nav className="space-y-1">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => {
                      setActiveTab(tab.id);
                      setMessage(null);
                      setErrors({});
                    }}
                    className={`w-full flex items-center px-4 py-3 text-sm font-medium rounded-lg transition-colors ${
                      activeTab === tab.id
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-700 hover:bg-gray-50'
                    }`}
                  >
                    <span className="text-xl mr-3">{tab.icon}</span>
                    {tab.name}
                  </button>
                ))}
              </nav>
            </Card>
          </div>

          {/* Content Area */}
          <div className="flex-1">
            {/* Message Alert */}
            {message && (
              <div
                className={`mb-6 px-4 py-3 rounded-lg ${
                  message.type === 'success'
                    ? 'bg-green-50 border border-green-200 text-green-700'
                    : 'bg-red-50 border border-red-200 text-red-700'
                }`}
              >
                {message.text}
              </div>
            )}

            {/* Personal Info Tab */}
            {activeTab === 'personal' && (
              <Card title="Personal Information">
                <form onSubmit={handlePersonalSubmit} className="space-y-6">
                  <Input
                    label="Full Name"
                    type="text"
                    value={personalData.full_name}
                    onChange={(e) =>
                      setPersonalData({ ...personalData, full_name: e.target.value })
                    }
                    placeholder="John Doe"
                    disabled={isLoading}
                  />

                  <Input
                    label="Email"
                    type="email"
                    value={user?.email || ''}
                    disabled
                    helperText="Email cannot be changed"
                  />

                  <Input
                    label="Phone"
                    type="tel"
                    value={personalData.phone}
                    onChange={(e) =>
                      setPersonalData({ ...personalData, phone: e.target.value })
                    }
                    placeholder="+1 (555) 123-4567"
                    disabled={isLoading}
                  />

                  <div className="flex justify-end">
                    <Button type="submit" variant="primary" isLoading={isLoading}>
                      Save Changes
                    </Button>
                  </div>
                </form>
              </Card>
            )}

            {/* Settings Tab */}
            {activeTab === 'settings' && (
              <Card title="Preferences">
                <form onSubmit={handleSettingsSubmit} className="space-y-6">
                  <div>
                    <label htmlFor="currency" className="block text-sm font-medium text-gray-700 mb-1">
                      Currency
                    </label>
                    <select
                      id="currency"
                      value={settingsData.currency}
                      onChange={(e) =>
                        setSettingsData({ ...settingsData, currency: e.target.value })
                      }
                      disabled={isLoading}
                      className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    >
                      {CURRENCIES.map((curr) => (
                        <option key={curr.code} value={curr.code}>
                          {curr.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label htmlFor="timezone" className="block text-sm font-medium text-gray-700 mb-1">
                      Timezone
                    </label>
                    <select
                      id="timezone"
                      value={settingsData.timezone}
                      onChange={(e) =>
                        setSettingsData({ ...settingsData, timezone: e.target.value })
                      }
                      disabled={isLoading}
                      className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
                    >
                      {TIMEZONES.map((tz) => (
                        <option key={tz} value={tz}>
                          {tz}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="flex justify-end">
                    <Button type="submit" variant="primary" isLoading={isLoading}>
                      Save Settings
                    </Button>
                  </div>
                </form>
              </Card>
            )}

            {/* Security Tab */}
            {activeTab === 'security' && (
              <Card title="Change Password">
                <form onSubmit={handleSecuritySubmit} className="space-y-6">
                  <Input
                    label="Current Password"
                    type="password"
                    value={securityData.old_password}
                    onChange={(e) =>
                      setSecurityData({ ...securityData, old_password: e.target.value })
                    }
                    error={errors.old_password}
                    placeholder="••••••••"
                    disabled={isLoading}
                  />

                  <Input
                    label="New Password"
                    type="password"
                    value={securityData.new_password}
                    onChange={(e) =>
                      setSecurityData({ ...securityData, new_password: e.target.value })
                    }
                    error={errors.new_password}
                    placeholder="••••••••"
                    helperText="At least 8 characters"
                    disabled={isLoading}
                  />

                  <Input
                    label="Confirm New Password"
                    type="password"
                    value={securityData.confirm_password}
                    onChange={(e) =>
                      setSecurityData({ ...securityData, confirm_password: e.target.value })
                    }
                    error={errors.confirm_password}
                    placeholder="••••••••"
                    disabled={isLoading}
                  />

                  <div className="flex justify-end">
                    <Button type="submit" variant="primary" isLoading={isLoading}>
                      Change Password
                    </Button>
                  </div>
                </form>
              </Card>
            )}

            {/* Account Tab */}
            {activeTab === 'account' && (
              <div className="space-y-6">
                <Card title="Account Information">
                  <dl className="grid grid-cols-1 gap-4">
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Account ID</dt>
                      <dd className="mt-1 text-sm text-gray-900">{user?.id}</dd>
                    </div>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Email</dt>
                      <dd className="mt-1 text-sm text-gray-900">{user?.email}</dd>
                    </div>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Email Status</dt>
                      <dd className="mt-1">
                        {user?.is_verified ? (
                          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                            ✓ Verified
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                            ⚠ Not Verified
                          </span>
                        )}
                      </dd>
                    </div>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Account Status</dt>
                      <dd className="mt-1">
                        {user?.is_active ? (
                          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                            Active
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                            Inactive
                          </span>
                        )}
                      </dd>
                    </div>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Member Since</dt>
                      <dd className="mt-1 text-sm text-gray-900">
                        {user?.created_at && format(new Date(user.created_at), 'MMMM dd, yyyy')}
                      </dd>
                    </div>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Last Updated</dt>
                      <dd className="mt-1 text-sm text-gray-900">
                        {user?.updated_at && format(new Date(user.updated_at), 'MMMM dd, yyyy')}
                      </dd>
                    </div>
                  </dl>
                </Card>

                {/* Danger Zone */}
                <Card title="Danger Zone">
                  <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                    <h4 className="text-sm font-medium text-red-800 mb-2">
                      Delete Account
                    </h4>
                    <p className="text-sm text-red-700 mb-4">
                      Once you delete your account, there is no going back. All your data will be permanently deleted.
                    </p>
                    <Button
                      variant="primary"
                      className="bg-red-600 hover:bg-red-700"
                      onClick={() => alert('Account deletion would be implemented here')}
                    >
                      Delete My Account
                    </Button>
                  </div>
                </Card>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

