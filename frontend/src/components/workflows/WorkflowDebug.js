import React, { useState, useEffect } from 'react';
import workflowAPI from '../../services/api/workflowApi';

export default function WorkflowDebug() {
  const [debugInfo, setDebugInfo] = useState({});
  const [testResults, setTestResults] = useState({});

  useEffect(() => {
    runDebugTests();
  }, []);

  const runDebugTests = async () => {
    const results = {
      timestamp: new Date().toISOString(),
      mode: 'MVP - No Authentication',
      userInfo: sessionStorage.getItem('wewake_user_info'),
      tokenCheck: null,
      apiTest: null,
      workflowTest: null
    };

    // Test 1: Check tokens in localStorage
    try {
      const tokens = localStorage.getItem('authTokens');
      if (tokens) {
        const parsedTokens = JSON.parse(tokens);
        results.tokenCheck = {
          success: true,
          hasAccessToken: !!parsedTokens.access_token,
          hasIdToken: !!parsedTokens.id_token,
          hasRefreshToken: !!parsedTokens.refresh_token,
          tokenStructure: Object.keys(parsedTokens)
        };
      } else {
        results.tokenCheck = {
          success: false,
          error: 'No tokens found in localStorage'
        };
      }
    } catch (error) {
      results.tokenCheck = {
        success: false,
        error: error.message
      };
    }

    // Test 2: Test API connectivity
    try {
      const response = await fetch('http://localhost:5000/api/public/info');
      const data = await response.json();
      results.apiTest = {
        success: true,
        status: response.status,
        data: data
      };
    } catch (error) {
      results.apiTest = {
        success: false,
        error: error.message
      };
    }

    // Test 3: Test authenticated workflow API call
    try {
      const response = await workflowAPI.apiCall('/api/workflows');
      results.workflowTest = {
        success: true,
        workflowCount: response.workflows ? response.workflows.length : 0,
        data: response
      };
    } catch (error) {
      results.workflowTest = {
        success: false,
        error: error.message
      };
    }

    setTestResults(results);
  };

  const refreshTests = () => {
    setTestResults({});
    runDebugTests();
  };

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg">
        <div className="p-6 border-b border-slate-200">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold text-slate-900">🔍 Workflow Debug Panel</h2>
            <button
              onClick={refreshTests}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
            >
              🔄 Refresh Tests
            </button>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* User Info */}
          <div className="bg-slate-50 p-4 rounded-lg">
            <h3 className="font-semibold text-slate-900 mb-2">👤 User Information (MVP Mode)</h3>
            <div className="text-sm">
              <p><strong>Mode:</strong> No Authentication (MVP)</p>
              <p><strong>User Data:</strong> {sessionStorage.getItem('wewake_user_info') ? 'Collected' : 'Not Collected'}</p>
              <pre className="mt-2 p-2 bg-gray-100 rounded text-xs overflow-auto">
                {sessionStorage.getItem('wewake_user_info') || 'No user information collected yet'}
              </pre>
            </div>
          </div>

          {/* Test Results */}
          {Object.keys(testResults).length > 0 && (
            <div className="space-y-4">
              <h3 className="font-semibold text-slate-900">🧪 Test Results</h3>
              
              {/* Token Test */}
              <div className="bg-slate-50 p-4 rounded-lg">
                <h4 className="font-medium text-slate-800 mb-2">
                  🔑 Token Test {testResults.tokenCheck?.success ? '✅' : '❌'}
                </h4>
                <div className="text-sm">
                  {testResults.tokenCheck?.success ? (
                    <div>
                      <p>Access Token: {testResults.tokenCheck.hasAccessToken ? '✅' : '❌'}</p>
                      <p>ID Token: {testResults.tokenCheck.hasIdToken ? '✅' : '❌'}</p>
                      <p>Refresh Token: {testResults.tokenCheck.hasRefreshToken ? '✅' : '❌'}</p>
                      <p>Structure: {testResults.tokenCheck.tokenStructure?.join(', ')}</p>
                    </div>
                  ) : (
                    <p className="text-red-600">Error: {testResults.tokenCheck?.error}</p>
                  )}
                </div>
              </div>

              {/* API Test */}
              <div className="bg-slate-50 p-4 rounded-lg">
                <h4 className="font-medium text-slate-800 mb-2">
                  🌐 API Connectivity Test {testResults.apiTest?.success ? '✅' : '❌'}
                </h4>
                <div className="text-sm">
                  {testResults.apiTest?.success ? (
                    <div>
                      <p>Status: {testResults.apiTest.status}</p>
                      <p>Service: {testResults.apiTest.data?.service}</p>
                      <p>Authenticated: {testResults.apiTest.data?.authenticated ? 'Yes' : 'No'}</p>
                    </div>
                  ) : (
                    <p className="text-red-600">Error: {testResults.apiTest?.error}</p>
                  )}
                </div>
              </div>

              {/* Workflow Test */}
              <div className="bg-slate-50 p-4 rounded-lg">
                <h4 className="font-medium text-slate-800 mb-2">
                  📋 Workflow API Test {testResults.workflowTest?.success ? '✅' : '❌'}
                </h4>
                <div className="text-sm">
                  {testResults.workflowTest?.success ? (
                    <div>
                      <p><strong>Workflow Count:</strong> {testResults.workflowTest.workflowCount}</p>
                      {testResults.workflowTest.data?.workflows?.map((wf, i) => (
                        <p key={i}>• {wf.name} ({wf.status})</p>
                      ))}
                    </div>
                  ) : (
                    <p className="text-red-600">Error: {testResults.workflowTest?.error}</p>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Raw Debug Data */}
          {Object.keys(testResults).length > 0 && (
            <div className="bg-slate-50 p-4 rounded-lg">
              <h4 className="font-medium text-slate-800 mb-2">🔍 Raw Debug Data</h4>
              <pre className="text-xs overflow-x-auto bg-white p-2 rounded border">
                {JSON.stringify(testResults, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
} 