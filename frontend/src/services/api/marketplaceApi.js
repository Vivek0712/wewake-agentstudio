import { API_BASE_URL } from '../../utils/constants/api';

class MarketplaceApi {
  constructor() {
    // Backend marketplace routes are registered under the /api prefix
    this.baseUrl = `${API_BASE_URL}/api/marketplace`;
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

  async listAgentsPublic() {
    const url = `${this.baseUrl}/items?type=agent&visibility=public`;
    const response = await fetch(url, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' }
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  async searchItems(query = '', type = '', category = '') {
    try {
      const params = new URLSearchParams();
      if (query) params.append('q', query);
      if (type) params.append('type', type);
      if (category) params.append('category', category);

      const response = await fetch(`${this.baseUrl}/search?${params}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error searching marketplace items:', error);
      throw error;
    }
  }

  async getItem(itemId) {
    try {
      const response = await fetch(`${this.baseUrl}/items/${itemId}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error getting marketplace item:', error);
      throw error;
    }
  }

  async listAllItems() {
    try {
      const response = await fetch(`${this.baseUrl}/items`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error listing marketplace items:', error);
      throw error;
    }
  }

  async downloadPrivateConfiguration(itemId) {
    try {
      const response = await fetch(`${this.baseUrl}/items/${itemId}/download-private`, {
        method: 'GET',
        headers: await this.getAuthHeaders(),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error downloading private configuration:', error);
      throw error;
    }
  }

  async getStats() {
    try {
      const response = await fetch(`${this.baseUrl}/stats`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error getting marketplace stats:', error);
      return { success: false, error: error.message };
    }
  }

  async cloneToDraft(itemId) {
    try {
      const response = await fetch(`${this.baseUrl}/items/${itemId}/clone-to-draft`, {
        method: 'POST',
        headers: await this.getAuthHeaders(),
      });

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error cloning to draft:', error);
      return { success: false, error: error.message };
    }
  }

  async generateCode(itemId) {
    try {
      const response = await fetch(`${this.baseUrl}/items/${itemId}/generate-code`, {
        method: 'POST',
        headers: await this.getAuthHeaders(),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Error generating code:', error);
      return { success: false, error: error.message };
    }
  }
}

const marketplaceApi = new MarketplaceApi();
export default marketplaceApi;