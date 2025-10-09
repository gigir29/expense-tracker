import api, { handleApiError } from './api';

// Types
export interface Category {
  id: number;
  name: string;
  color: string;
  icon?: string;
  user_id?: number;
  is_system: boolean;
  created_at: string;
  updated_at: string;
}

export interface CategoryCreate {
  name: string;
  color: string;
  icon?: string;
}

export interface CategoryUpdate {
  name?: string;
  color?: string;
  icon?: string;
}

export interface CategoryListResponse {
  categories: Category[];
  total: number;
  system_count: number;
  user_count: number;
  page: number;
  page_size: number;
}

// Category Service
class CategoryService {
  /**
   * List all categories (system + user)
   */
  async list(params?: {
    page?: number;
    page_size?: number;
    include_system?: boolean;
  }): Promise<CategoryListResponse> {
    try {
      const response = await api.get('/categories', { params });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get a specific category by ID
   */
  async get(id: number): Promise<Category> {
    try {
      const response = await api.get(`/categories/${id}`);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Create a new custom category
   */
  async create(data: CategoryCreate): Promise<Category> {
    try {
      const response = await api.post('/categories', data);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Update a custom category
   */
  async update(id: number, data: CategoryUpdate): Promise<Category> {
    try {
      const response = await api.put(`/categories/${id}`, data);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Delete a custom category
   */
  async delete(id: number): Promise<void> {
    try {
      await api.delete(`/categories/${id}`);
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Search categories by name
   */
  async search(query: string, limit = 10): Promise<Category[]> {
    try {
      const response = await api.get('/categories/search', {
        params: { q: query, limit },
      });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }
}

export default new CategoryService();

