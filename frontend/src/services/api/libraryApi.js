import { API_BASE_URL } from '../../utils/constants/api';

class LibraryAPI {
  constructor() {
    this.baseURL = `${API_BASE_URL}/api/library`;
  }

  // Get user ID from sessionStorage (session-based, cleared on browser close or sign out)
  getUserId() {
    try {
      const userInfo = sessionStorage.getItem('wewake_user_info');
      if (userInfo) {
        const parsedInfo = JSON.parse(userInfo);
        return parsedInfo.user_id;
      }
      return 'anonymous';
    } catch (error) {
      console.error('Error parsing user info:', error);
      return 'anonymous';
    }
  }

  async getAuthHeaders() {
    return {
      'Content-Type': 'application/json'
    };
  }

  async publishToLibrary(itemData) {
    try {
      const userId = this.getUserId();
      const dataWithUser = { ...itemData, user_id: userId };
      
      const response = await fetch(`${this.baseURL}/publish`, {
        method: 'POST',
        headers: await this.getAuthHeaders(),
        body: JSON.stringify(dataWithUser),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error publishing to library:', error);
      return { success: false, error: error.message };
    }
  }

  async listLibraryItems(type = null) {
    try {
      const userId = this.getUserId();
      const queryParams = new URLSearchParams();
      queryParams.append('user_id', userId);
      if (type) {
        queryParams.append('type', type);
      }

      const response = await fetch(`${this.baseURL}/items?${queryParams}`, {
        method: 'GET',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error listing library items:', error);
      return { success: false, error: error.message };
    }
  }

  async getLibraryItem(itemId, includePrivate = true) {
    try {
      const queryParams = new URLSearchParams();
      queryParams.append('include_private', includePrivate.toString());

      const response = await fetch(`${this.baseURL}/items/${itemId}?${queryParams}`, {
        method: 'GET',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error getting library item:', error);
      return { success: false, error: error.message };
    }
  }

  async updateLibraryItem(itemId, updates) {
    try {
      const response = await fetch(`${this.baseURL}/items/${itemId}`, {
        method: 'PUT',
        headers: await this.getAuthHeaders(),
        body: JSON.stringify(updates),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error updating library item:', error);
      return { success: false, error: error.message };
    }
  }

  async deleteLibraryItem(itemId) {
    try {
      const response = await fetch(`${this.baseURL}/items/${itemId}`, {
        method: 'DELETE',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error deleting library item:', error);
      return { success: false, error: error.message };
    }
  }

  async downloadPrivateConfiguration(itemId) {
    try {
      const response = await fetch(`${this.baseURL}/items/${itemId}/download-private`, {
        method: 'GET',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error downloading private configuration:', error);
      return { success: false, error: error.message };
    }
  }

  async publishToMarketplace(itemId) {
    try {
      const userId = this.getUserId();
      const queryParams = new URLSearchParams();
      if (userId) {
        queryParams.append('user_id', userId);
      }

      const response = await fetch(`${this.baseURL}/items/${itemId}/publish-to-marketplace?${queryParams}`, {
        method: 'POST',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error publishing to marketplace:', error);
      return { success: false, error: error.message };
    }
  }

  async searchLibraryItems(query, type = null) {
    try {
      const queryParams = new URLSearchParams();
      queryParams.append('q', query);
      if (type) {
        queryParams.append('type', type);
      }

      const response = await fetch(`${this.baseURL}/search?${queryParams}`, {
        method: 'GET',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error searching library items:', error);
      return { success: false, error: error.message };
    }
  }

  async getLibraryStats() {
    try {
      const response = await fetch(`${this.baseURL}/stats`, {
        method: 'GET',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error getting library stats:', error);
      return { success: false, error: error.message };
    }
  }

  async moveToDraft(itemId) {
    try {
      const response = await fetch(`${this.baseURL}/items/${itemId}/move-to-draft`, {
        method: 'POST',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error moving to draft:', error);
      return { success: false, error: error.message };
    }
  }

  async unpublishFromMarketplace(itemId) {
    try {
      const response = await fetch(`${this.baseURL}/items/${itemId}/unpublish-marketplace`, {
        method: 'POST',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error unpublishing from marketplace:', error);
      return { success: false, error: error.message };
    }
  }
}

const libraryApi = new LibraryAPI();
export default libraryApi;
