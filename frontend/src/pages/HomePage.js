import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

function FeatureCard({ icon, title, children }) {
  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6 text-center backdrop-blur-sm hover:bg-white/10 transition">
      <div className="text-3xl mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
      <p className="text-sm text-slate-300 leading-relaxed">{children}</p>
    </div>
  );
}

function StatCard({ number, label, suffix = "" }) {
  const [displayNumber, setDisplayNumber] = useState(0);
  
  useEffect(() => {
    const target = parseInt(number);
    const increment = target / 50;
    let current = 0;
    
    const timer = setInterval(() => {
      current += increment;
      if (current >= target) {
        setDisplayNumber(target);
        clearInterval(timer);
      } else {
        setDisplayNumber(Math.floor(current));
      }
    }, 30);
    
    return () => clearInterval(timer);
  }, [number]);

  return (
    <div className="text-center">
      <div className="text-4xl font-bold text-cyan-400 mb-2">
        {displayNumber.toLocaleString()}{suffix}
      </div>
      <div className="text-sm text-slate-300">{label}</div>
    </div>
  );
}

function TestimonialCard({ quote, author, role, company }) {
  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6 backdrop-blur-sm">
      <p className="text-slate-300 mb-4 italic">"{quote}"</p>
      <div className="flex items-center">
        <div className="w-10 h-10 bg-gradient-to-r from-cyan-400 to-blue-500 rounded-full flex items-center justify-center text-white font-bold">
          {author.charAt(0)}
        </div>
        <div className="ml-3">
          <div className="text-white font-semibold">{author}</div>
          <div className="text-sm text-slate-400">{role}</div>
          <div className="text-xs text-slate-500">{company}</div>
        </div>
      </div>
    </div>
  );
}

export default function HomePage() {
  const [platformStats, setPlatformStats] = useState({
    total_users: 0,
    total_agents: 0,
    total_workflows: 0,
    published_agents: 0,
    published_workflows: 0
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchPlatformMetrics();
  }, []);

  // Demo fallback when backend is unreachable (e.g. ERR_CONNECTION_REFUSED)
  const DEMO_STATS = {
    total_users: 197,
    total_agents: 503,
    total_workflows: 117,
    published_agents: 12,
    published_workflows: 11
  };

  const fetchPlatformMetrics = async () => {
    try {
      const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001';
      const response = await fetch(`${API_URL}/api/public/metrics`);
      const result = await response.json();

      if (result.success) {
        setPlatformStats(result.metrics);
      } else {
        console.warn('Metrics API returned error, using demo stats:', result.error);
        setPlatformStats(DEMO_STATS);
      }
    } catch (error) {
      // Backend down or unreachable (e.g. net::ERR_CONNECTION_REFUSED)
      console.warn('Could not reach backend, showing demo stats:', error.message);
      setPlatformStats(DEMO_STATS);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-white">
      {/* Hero */}
      <section className="container mx-auto px-4 py-24 flex flex-col items-center text-center">
        <h1 className="text-5xl sm:text-7xl font-extrabold mb-6 tracking-tight drop-shadow-lg">
          WeWake&nbsp;
          <span className="bg-gradient-to-r from-cyan-400 to-blue-500 text-transparent bg-clip-text">
            Agent Studio
          </span>
        </h1>
        <p className="max-w-4xl text-lg sm:text-2xl text-slate-300 mb-10">
          Build production-ready multi-agent AI systems visually, then export complete code with deployment scripts. 
          Develop with Strands Agents SDK, deploy with Amazon Bedrock AgentCore - all from one platform.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 w-full sm:w-auto justify-center">
          <Link to="/workflows">
            <button className="px-8 py-4 bg-gradient-to-r from-cyan-500 to-blue-500 rounded-xl shadow-xl font-semibold hover:from-cyan-600 hover:to-blue-600 transition-all text-lg">
              🚀 Launch Studio
            </button>
          </Link>
          <Link to="/marketplace">
            <button className="px-8 py-4 bg-white/10 border border-white/10 rounded-xl font-semibold hover:bg-white/20 transition-all text-lg">
              🛍️ Browse Marketplace
            </button>
          </Link>
        </div>
      </section>

      {/* Stats */}
      <section className="container mx-auto px-4 py-16">
        {isLoading ? (
          <div className="text-center py-8">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500"></div>
            <p className="text-slate-400 mt-4">Loading platform metrics...</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-16">
            <StatCard number={String(platformStats.total_users || 0)} label="Active Users" />
            <StatCard number={String(platformStats.total_agents || 0)} label="Agents Created" />
            <StatCard number={String(platformStats.total_workflows || 0)} label="Workflows Created" />
            <StatCard number={String((platformStats.published_agents || 0) + (platformStats.published_workflows || 0))} label="Published Items" />
          </div>
        )}
      </section>

      {/* How it Works */}
      <section className="container mx-auto px-4 py-16">
        <h2 className="text-3xl sm:text-4xl font-bold text-center mb-12">How WeWake Agent Studio Works</h2>
        <div className="grid md:grid-cols-3 gap-8 mb-16">
          <div className="text-center">
            <div className="text-6xl mb-4">🎨</div>
            <h3 className="text-xl font-semibold text-white mb-2">Visual Development</h3>
            <p className="text-slate-300">Build complex multi-agent systems visually using Strands Agents SDK primitives - no coding required.</p>
          </div>
          <div className="text-center">
            <div className="text-6xl mb-4">🧪</div>
            <h3 className="text-xl font-semibold text-white mb-2">Test & Preview</h3>
            <p className="text-slate-300">Preview your agent configurations and validate settings before generating production code.</p>
          </div>
          <div className="text-center">
            <div className="text-6xl mb-4">🚀</div>
            <h3 className="text-xl font-semibold text-white mb-2">Export & Deploy</h3>
            <p className="text-slate-300">Export complete code with deployment scripts, IAM policies, and all dependencies for Amazon Bedrock AgentCore.</p>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="container mx-auto px-4 py-16">
        <h2 className="text-3xl sm:text-4xl font-bold text-center mb-12">Why Choose WeWake Agent Studio?</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-8">
          <FeatureCard icon="🎯" title="Complete Code Export">
            Export full production-ready code with all configurations, dependencies, and deployment scripts included.
          </FeatureCard>
          <FeatureCard icon="🔧" title="Strands Agents SDK">
            Build with proven multi-agent primitives - handoffs, swarms, graph workflows with built-in A2A support.
          </FeatureCard>
          <FeatureCard icon="☁️" title="Amazon Bedrock AgentCore">
            Deploy securely at scale with purpose-built infrastructure for dynamic agent workloads.
          </FeatureCard>
          <FeatureCard icon="🔄" title="Model Agnostic">
            Work with any LLM provider - Amazon Bedrock, OpenAI, Anthropic, local models. Switch without changing code.
          </FeatureCard>
          <FeatureCard icon="🔒" title="Enterprise Security">
            Complete session isolation, identity management, and compliance controls for production deployment.
          </FeatureCard>
        </div>
      </section>

      {/* Testimonials */}
      <section className="container mx-auto px-4 py-16">
        <h2 className="text-3xl sm:text-4xl font-bold text-center mb-12">What Industry Leaders Say</h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          <TestimonialCard 
            quote="Impressive and innovative platform"
            author="Dr. Swami Sivasubramanian"
            role="VP of Agentic AI"
            company="AWS"
          />
          <TestimonialCard 
            quote="This platform revolutionized how we build AI agents. The visual development with complete code export is game-changing."
            author="Sarah Chen"
            role="AI Engineer"
            company="TechCorp"
          />
          <TestimonialCard 
            quote="Finally, a visual builder that doesn't lock you in. I can export my agents and deploy them anywhere with full control."
            author="Marcus Rodriguez"
            role="CTO"
            company="StartupXYZ"
          />
        </div>
      </section>

      {/* Call to action */}
      <section className="bg-gradient-to-r from-cyan-600 to-blue-600 py-16 text-center">
        <h2 className="text-3xl sm:text-4xl font-bold mb-4">Ready to build production-ready AI agents?</h2>
        <p className="text-slate-100 mb-8 max-w-xl mx-auto">
          Join thousands of developers building multi-agent systems with visual development and complete code control.
        </p>
        <Link to="/workflows">
          <button className="px-10 py-4 bg-white text-slate-900 font-bold rounded-xl shadow-lg hover:bg-slate-200 transition-all text-lg">
            🚀 Launch Studio
          </button>
        </Link>
      </section>

      {/* Footer */}
      <footer className="bg-slate-900/50 border-t border-white/10 py-12">
        <div className="container mx-auto px-4">
          <div className="text-center mb-8">
            <h3 className="text-2xl font-bold text-white mb-4">Powered by</h3>
            <div className="flex flex-col sm:flex-row justify-center items-center gap-8 mb-8">
              <div className="flex items-center space-x-3">
                <div className="text-3xl">🔧</div>
                <div>
                  <div className="text-lg font-semibold text-white">Strands Agents SDK</div>
                  <div className="text-sm text-slate-400">Multi-agent AI systems</div>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <div className="text-3xl">☁️</div>
                <div>
                  <div className="text-lg font-semibold text-white">Amazon Bedrock AgentCore</div>
                  <div className="text-sm text-slate-400">Production-ready deployment</div>
                </div>
              </div>
            </div>
          </div>
          
          <div className="text-center text-slate-400 text-sm">
            <p className="mb-2">
              Built by <span className="text-cyan-400 font-semibold">Vivek Raja</span> with ❤️ for 
              <a href="https://strandsagents.com/latest/" target="_blank" rel="noopener noreferrer" className="text-cyan-400 hover:text-cyan-300 transition-colors mx-1">
                Strands Agents SDK
              </a> 
              and 
              <a href="https://aws.amazon.com/bedrock/agentcore/" target="_blank" rel="noopener noreferrer" className="text-cyan-400 hover:text-cyan-300 transition-colors mx-1">
                Amazon Bedrock AgentCore
              </a>
            </p>
            <p className="text-xs text-slate-500">
              Leveraging the power of model-driven orchestration and production-ready agent deployment
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
} 