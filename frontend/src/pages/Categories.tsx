import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useNotification } from '../context/NotificationContext';
import { ConfirmModal } from '../components';
import categoryService from '../services/categories';

interface Category {
  id: number;
  name: string;
  color: string;
  is_system: boolean;
  created_at?: string;
  updated_at?: string;
}

export default function Categories() {
  const { success, error: notifyError } = useNotification();
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Form states
  const [isAddFormOpen, setIsAddFormOpen] = useState(false);
  const [isEditFormOpen, setIsEditFormOpen] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<Category | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form data
  const [formData, setFormData] = useState({
    name: '',
    color: '#3b82f6',
  });

  // Delete confirmation modal
  const [deleteModal, setDeleteModal] = useState<{
    isOpen: boolean;
    categoryId: number | null;
    categoryName: string;
  }>({
    isOpen: false,
    categoryId: null,
    categoryName: '',
  });

  useEffect(() => {
    loadCategories();
  }, []);

  const loadCategories = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await categoryService.list();
      setCategories(response.categories || response);
    } catch (err) {
      console.error('Failed to load categories:', err);
      setError('Failed to load categories. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      await categoryService.create({
        name: formData.name,
        color: formData.color,
      });
      
      success('Category created successfully!');
      setIsAddFormOpen(false);
      setFormData({ name: '', color: '#3b82f6' });
      loadCategories();
    } catch (err: any) {
      console.error('Failed to create category:', err);
      notifyError(err.message || 'Failed to create category');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleEditCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCategory) return;

    setIsSubmitting(true);
    try {
      await categoryService.update(selectedCategory.id, {
        name: formData.name,
        color: formData.color,
      });
      
      success('Category updated successfully!');
      setIsEditFormOpen(false);
      setSelectedCategory(null);
      setFormData({ name: '', color: '#3b82f6' });
      loadCategories();
    } catch (err: any) {
      console.error('Failed to update category:', err);
      notifyError(err.message || 'Failed to update category');
    } finally {
      setIsSubmitting(false);
    }
  };

  const openDeleteModal = (id: number, name: string) => {
    setDeleteModal({
      isOpen: true,
      categoryId: id,
      categoryName: name,
    });
  };

  const closeDeleteModal = () => {
    setDeleteModal({
      isOpen: false,
      categoryId: null,
      categoryName: '',
    });
  };

  const handleDeleteCategory = async () => {
    if (!deleteModal.categoryId) return;

    setIsSubmitting(true);
    try {
      await categoryService.delete(deleteModal.categoryId);
      success('Category deleted successfully!');
      loadCategories();
      closeDeleteModal();
    } catch (err: any) {
      console.error('Failed to delete category:', err);
      notifyError(err.message || 'Failed to delete category');
    } finally {
      setIsSubmitting(false);
    }
  };

  const openEditForm = (category: Category) => {
    setSelectedCategory(category);
    setFormData({
      name: category.name,
      color: category.color,
    });
    setIsEditFormOpen(true);
  };

  const closeForms = () => {
    setIsAddFormOpen(false);
    setIsEditFormOpen(false);
    setSelectedCategory(null);
    setFormData({ name: '', color: '#3b82f6' });
  };

  const handleFormChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  if (isLoading) {
    return (
      <div className="categories-container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading categories...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="categories-container">
      {/* Header */}
      <div className="categories-header">
        <div className="categories-header-content">
          <div>
            <h1>Categories</h1>
            <p>Manage your expense categories</p>
          </div>
          <div className="categories-actions">
            <Link to="/dashboard" className="btn-secondary">
              ← Back to Dashboard
            </Link>
            <button
              onClick={() => setIsAddFormOpen(true)}
              className="btn-primary"
            >
              + Add Category
            </button>
          </div>
        </div>
      </div>

      {/* Info Banner */}
      <div className="info-banner">
        <div className="info-content">
          <div className="info-icon">ℹ️</div>
          <div className="info-text">
            <h3>About Categories</h3>
            <p>
              System categories are provided by default and cannot be modified.
              You can create custom categories to better organize your expenses.
            </p>
          </div>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <div className="error-container">
          <p>{error}</p>
          <button onClick={loadCategories} className="btn-primary">
            Retry
          </button>
        </div>
      )}

      {/* Categories Grid */}
      <div className="categories-content">
        {categories.length > 0 ? (
          <div className="categories-grid">
            {categories.map((category) => (
              <div key={category.id} className="category-card">
                <div className="category-header">
                  <div 
                    className="category-color-circle"
                    style={{ backgroundColor: category.color }}
                  >
                    {category.name.charAt(0).toUpperCase()}
                  </div>
                  <div className="category-info">
                    <h3 className="category-name">{category.name}</h3>
                    <p className="category-color-code">{category.color}</p>
                  </div>
                </div>
                
                <div className="category-actions">
                  {!category.is_system && (
                    <>
                      <button
                        onClick={() => openEditForm(category)}
                        className="btn-secondary btn-sm"
                        title="Edit category"
                      >
                        ✏️ Edit
                      </button>
                      <button
                        onClick={() => openDeleteModal(category.id, category.name)}
                        className="btn-danger btn-sm"
                        title="Delete category"
                      >
                        🗑️ Delete
                      </button>
                    </>
                  )}
                  {category.is_system && (
                    <span className="system-badge">System Category</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <div className="empty-icon">🏷️</div>
            <h3>No categories found</h3>
            <p>Create your first custom category to organize your expenses.</p>
            <button
              onClick={() => setIsAddFormOpen(true)}
              className="btn-primary"
            >
              Create Your First Category
            </button>
          </div>
        )}
      </div>

      {/* Add Category Form */}
      {isAddFormOpen && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div className="modal-header">
              <h2>Add New Category</h2>
              <button onClick={closeForms} className="modal-close">×</button>
            </div>
            
            <form onSubmit={handleAddCategory} className="category-form">
              <div className="form-group">
                <label htmlFor="category-name" className="form-label">
                  Category Name <span className="required">*</span>
                </label>
                <input
                  id="category-name"
                  type="text"
                  required
                  className="input-field"
                  placeholder="Enter category name"
                  value={formData.name}
                  onChange={(e) => handleFormChange('name', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label htmlFor="category-color" className="form-label">
                  Color <span className="required">*</span>
                </label>
                <div className="color-input-container">
                  <input
                    id="category-color"
                    type="color"
                    className="color-input"
                    value={formData.color}
                    onChange={(e) => handleFormChange('color', e.target.value)}
                  />
                  <input
                    type="text"
                    className="color-text-input"
                    placeholder="#3b82f6"
                    value={formData.color}
                    onChange={(e) => handleFormChange('color', e.target.value)}
                  />
                </div>
              </div>

              <div className="form-actions">
                <button
                  type="button"
                  onClick={closeForms}
                  className="btn-secondary"
                  disabled={isSubmitting}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? 'Creating...' : 'Create Category'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Category Form */}
      {isEditFormOpen && selectedCategory && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div className="modal-header">
              <h2>Edit Category</h2>
              <button onClick={closeForms} className="modal-close">×</button>
            </div>
            
            <form onSubmit={handleEditCategory} className="category-form">
              <div className="form-group">
                <label htmlFor="edit-category-name" className="form-label">
                  Category Name <span className="required">*</span>
                </label>
                <input
                  id="edit-category-name"
                  type="text"
                  required
                  className="input-field"
                  placeholder="Enter category name"
                  value={formData.name}
                  onChange={(e) => handleFormChange('name', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label htmlFor="edit-category-color" className="form-label">
                  Color <span className="required">*</span>
                </label>
                <div className="color-input-container">
                  <input
                    id="edit-category-color"
                    type="color"
                    className="color-input"
                    value={formData.color}
                    onChange={(e) => handleFormChange('color', e.target.value)}
                  />
                  <input
                    type="text"
                    className="color-text-input"
                    placeholder="#3b82f6"
                    value={formData.color}
                    onChange={(e) => handleFormChange('color', e.target.value)}
                  />
                </div>
              </div>

              <div className="form-actions">
                <button
                  type="button"
                  onClick={closeForms}
                  className="btn-secondary"
                  disabled={isSubmitting}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? 'Updating...' : 'Update Category'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      <ConfirmModal
        isOpen={deleteModal.isOpen}
        onClose={closeDeleteModal}
        onConfirm={handleDeleteCategory}
        title="Delete Category"
        message={`Are you sure you want to delete the category "${deleteModal.categoryName}"? This action cannot be undone.`}
        confirmText="Delete"
        cancelText="Cancel"
        type="danger"
        isLoading={isSubmitting}
      />
    </div>
  );
}

