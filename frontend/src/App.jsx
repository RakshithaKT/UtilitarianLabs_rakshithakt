import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer,
  LineChart, Line, AreaChart, Area, PieChart, Pie, Cell, LabelList
} from 'recharts';
import { Home, BarChart2, PieChart as PieIcon, Users, Menu, X, Info as InfoIcon } from 'lucide-react';

// Main App Layout
function App() {
  return (
    <Router>
      <Layout />
    </Router>
  );
}

const formatName = (name) => {
  if (name.includes('Somendra')) return 'Somendra T.';
  if (name.includes('Haji')) return 'Ghulam Mohd';
  if (name.includes('Shahid')) return 'Shahid M.';
  if (name.includes('Atul')) return 'Atul P.';
  if (name.includes('Dinesh')) return 'Dinesh K.';
  return name.split(' ')[0];
};

const getAvatarUrl = (name) => {
  if (name.includes('Dinesh')) return '/images/DineshKhatik.jpg';
  if (name.includes('Somendra')) return '/images/somendra_tomar.jpg';
  if (name.includes('Haji') || name.includes('Ghulam')) return '/images/ghulam_mohammed.jpg';
  if (name.includes('Shahid')) return '/images/shahid_manzoor.jpg';
  if (name.includes('Atul')) return '/images/Atul_pradhan.jpg';
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(formatName(name))}&background=151e2e&color=fff&size=128&bold=true`;
};

const COLORS = ['#ff6600', '#3b82f6', '#10b981', '#8b5cf6', '#f43f5e', '#eab308', '#64748b'];

const AvatarLabel = (props) => {
  const { x, y, width, value, name } = props;
  const radius = 16;
  return (
    <g>
      <clipPath id={`clip-${value}`}>
        <circle cx={x + width / 2} cy={y - radius - 8} r={radius} />
      </clipPath>
      <circle cx={x + width / 2} cy={y - radius - 8} r={radius + 2} fill="#fff" />
      <image
        href={getAvatarUrl(value)}
        x={x + width / 2 - radius}
        y={y - radius * 2 - 8}
        height={radius * 2}
        width={radius * 2}
        clipPath={`url(#clip-${value})`}
      />
    </g>
  );
};

function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [data, setData] = useState(null);
  const location = useLocation();

  useEffect(() => {
    fetch('/data/dashboard_metrics.json')
      .then(res => res.json())
      .then(json => setData(json))
      .catch(err => console.error("Error loading data", err));
  }, []);

  if (!data) return <div className="min-h-screen flex items-center justify-center text-saffron-500 font-bold text-xl">Loading MLA Data...</div>;

  const navItems = [
    { path: '/', label: 'Overview', icon: <Home size={20} /> },
    { path: '/benchmark', label: 'Benchmarking', icon: <BarChart2 size={20} /> },
    { path: '/strategy', label: 'Content Strategy', icon: <PieIcon size={20} /> },
    { path: '/sentiment', label: 'Public Sentiment', icon: <Users size={20} /> },
  ];

  return (
    <div className="min-h-screen flex bg-slate-50 overflow-hidden font-sans">
      {/* Sidebar */}
      <aside className={`dashboard-sidebar fixed inset-y-0 left-0 z-50 w-64 transform ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'} lg:relative lg:translate-x-0 transition-transform duration-300 ease-in-out`}>
        <div className="p-6">
          <div className="flex items-center justify-between mb-8">
            <h1 className="text-2xl font-bold tracking-tight">MLA Insights</h1>
            <button className="lg:hidden text-white/80 hover:text-white" onClick={() => setSidebarOpen(false)}>
              <X size={24} />
            </button>
          </div>
          <nav className="space-y-2">
            {navItems.map((item) => (
              <Link 
                key={item.path} 
                to={item.path}
                onClick={() => window.innerWidth < 1024 && setSidebarOpen(false)}
              >
                <div className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}>
                  {item.icon}
                  <span>{item.label}</span>
                </div>
              </Link>
            ))}
          </nav>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col h-screen overflow-hidden">
        <header className="bg-white border-b border-slate-200 h-20 flex items-center justify-between px-6 sticky top-0 z-40 shadow-sm">
          <div className="flex items-center">
            <button className="lg:hidden mr-4 text-slate-500 hover:text-saffron-500 transition-colors" onClick={() => setSidebarOpen(true)}>
              <Menu size={24} />
            </button>
            <h2 className="text-2xl font-bold text-slate-800 tracking-tight flex items-center gap-2">
              Dinesh Khatik <span className="hidden sm:inline-block text-slate-400 font-medium text-sm mt-1">Performance Dashboard</span>
            </h2>
          </div>
          <div className="flex items-center gap-3 animate-fade-in">
            <div className="text-right hidden sm:block">
              <p className="text-sm font-bold text-slate-800 leading-tight">Dinesh Khatik</p>
              <p className="text-xs text-slate-500 leading-tight">MLA Candidate</p>
            </div>
            <img 
              src={getAvatarUrl("Dinesh Khatik")} 
              alt="Dinesh Khatik" 
              className="w-10 h-10 rounded-full border-2 border-saffron-500 shadow-md object-cover hover:scale-105 transition-transform cursor-pointer"
            />
          </div>
        </header>
        
        <div className="flex-1 overflow-auto p-6 md:p-8">
          <Routes>
            <Route path="/" element={<Overview data={data} />} />
            <Route path="/benchmark" element={<Benchmarking data={data} />} />
            <Route path="/strategy" element={<ContentStrategy data={data} />} />
            <Route path="/sentiment" element={<Sentiment data={data} />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}

// Pages
function Overview({ data }) {
  const dinesh = data["Dinesh Khatik"];
  
  const compKeys = Object.keys(data).filter(k => k!=='Dinesh Khatik' && k!=='General/Misc');
  const avgLikes = compKeys.reduce((acc, k) => acc + data[k].total_likes, 0) / compKeys.length;
  const avgComments = compKeys.reduce((acc, k) => acc + data[k].total_comments, 0) / compKeys.length;

  const areaData = [
    { name: 'Avg Competitor', likes: avgLikes, comments: avgComments },
    { name: 'Dinesh Khatik', likes: dinesh.total_likes, comments: dinesh.total_comments }
  ];
  
  return (
    <div className="space-y-6 animate-fade-in">
      <h3 className="text-2xl font-bold text-slate-800">Executive Summary</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard title="Total Followers" value={dinesh.followers.toLocaleString()} icon={<Users className="text-saffron-500" />} />
        <StatCard title="Total Posts" value={dinesh.total_posts.toLocaleString()} icon={<BarChart2 className="text-indigo-500" />} />
        <StatCard title="Total Likes" value={dinesh.total_likes.toLocaleString()} icon={<PieIcon className="text-rose-500" />} />
        <StatCard title="Total Comments" value={dinesh.total_comments.toLocaleString()} icon={<Home className="text-emerald-500" />} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
        <div className="dashboard-card animate-slide-up delay-100">
          <h4 className="text-lg font-bold mb-4 text-slate-700">Engagement Overview vs Average</h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={areaData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.1} vertical={false} />
                <XAxis dataKey="name" interval={0} axisLine={false} tickLine={false} />
                <YAxis axisLine={false} tickLine={false} />
                <RechartsTooltip cursor={{fill: 'rgba(0,0,0,0.02)'}} />
                <Legend />
                <Bar dataKey="likes" fill="#fb923c" radius={[4, 4, 0, 0]} />
                <Bar dataKey="comments" fill="#60a5fa" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="flex flex-col gap-6">
          <div className="dashboard-card bg-saffron-50/50 border-saffron-100 animate-slide-up delay-200">
            <h4 className="text-lg font-bold mb-4 text-slate-700 flex items-center"><PieIcon size={20} className="text-saffron-500 mr-2"/> Outreach Recommendations</h4>
            <ul className="space-y-4 text-slate-600">
              <li className="flex items-start bg-white p-3 rounded-lg shadow-sm border border-slate-100">
                <span className="h-6 w-6 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mr-3 mt-0.5 flex-shrink-0 font-bold">↑</span>
                <p className="text-sm"><strong>Boost Instagram Presence:</strong> Younger demographics are engaging more with competitors on Instagram. Try cross-posting 2 more Reels per week.</p>
              </li>
              <li className="flex items-start bg-white p-3 rounded-lg shadow-sm border border-slate-100">
                <span className="h-6 w-6 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center mr-3 mt-0.5 flex-shrink-0 font-bold">★</span>
                <p className="text-sm"><strong>Capitalize on Positive Sentiment:</strong> Your posts about 'Development' have 85% positive sentiment. Create a dedicated video series on recent local projects.</p>
              </li>
            </ul>
          </div>

          <div className="dashboard-card animate-slide-up delay-300">
            <h4 className="text-lg font-bold mb-4 text-slate-700">Key Insights</h4>
            <ul className="space-y-3 text-slate-600 text-sm">
              <li className="flex items-center">
                <div className="h-2 w-2 rounded-full bg-saffron-400 mr-3"></div>
                Primary engagement is generated from Facebook.
              </li>
              <li className="flex items-center">
                <div className="h-2 w-2 rounded-full bg-saffron-400 mr-3"></div>
                Sentiment leans significantly positive vs baseline.
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}

function Benchmarking({ data }) {
  const chartData = Object.keys(data)
    .filter(name => name !== 'General/Misc')
    .map(name => ({
      fullName: name,
      name: formatName(name),
      posts: data[name].total_posts,
      engagement: data[name].total_likes + data[name].total_comments,
    }));

  return (
    <div className="space-y-6 animate-fade-in">
      <h3 className="text-2xl font-bold text-slate-800">Competitor Benchmarking</h3>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="dashboard-card animate-slide-up delay-100 mt-6">
          <h4 className="text-lg font-bold mb-8 text-slate-700">Total Posts (Volume)</h4>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 35, right: 30, left: 0, bottom: 25 }}>
                <defs>
                  <linearGradient id="colorPosts" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#fb923c" stopOpacity={1}/>
                    <stop offset="95%" stopColor="#fed7aa" stopOpacity={0.8}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" opacity={0.1} vertical={false} />
                <XAxis dataKey="name" interval={0} angle={-25} textAnchor="end" height={60} axisLine={false} tickLine={false} />
                <YAxis axisLine={false} tickLine={false} />
                <RechartsTooltip cursor={{fill: 'rgba(255, 102, 0, 0.05)'}} />
                <Bar dataKey="posts" name="Total Posts" fill="url(#colorPosts)" radius={[6, 6, 0, 0]}>
                  <LabelList dataKey="fullName" content={<AvatarLabel />} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="dashboard-card animate-slide-up delay-200 mt-6">
          <h4 className="text-lg font-bold mb-8 text-slate-700">Total Engagement (Impact)</h4>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 35, right: 30, left: 20, bottom: 25 }}>
                <defs>
                  <linearGradient id="colorEngage" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#60a5fa" stopOpacity={1}/>
                    <stop offset="95%" stopColor="#bfdbfe" stopOpacity={0.8}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" opacity={0.1} vertical={false} />
                <XAxis dataKey="name" interval={0} angle={-25} textAnchor="end" height={60} axisLine={false} tickLine={false} />
                <YAxis axisLine={false} tickLine={false} />
                <RechartsTooltip cursor={{fill: 'rgba(59, 130, 246, 0.05)'}} formatter={(val) => val.toLocaleString()} />
                <Bar dataKey="engagement" name="Total Engagement" fill="url(#colorEngage)" radius={[6, 6, 0, 0]}>
                  <LabelList dataKey="fullName" content={<AvatarLabel />} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}

function ContentStrategy({ data }) {
  const dineshDomains = data["Dinesh Khatik"].domains;
  const domains = Object.keys(dineshDomains);
  
  // Data for Stacked Bar Chart
  const barData = domains.map(domain => {
    let obj = { domain };
    Object.keys(data).forEach(cand => {
      if(cand !== 'General/Misc') {
        obj[formatName(cand)] = data[cand].domains[domain];
      }
    });
    return obj;
  });

  // Data for Dinesh's Pie Chart
  const pieData = domains
    .map(domain => ({ name: domain, value: dineshDomains[domain] }))
    .filter(d => d.value > 0);

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <h3 className="text-2xl font-bold text-slate-800">Domain & Content Strategy</h3>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Dinesh Pie Chart */}
        <div className="dashboard-card lg:col-span-1">
          <h4 className="text-lg font-bold mb-2 text-slate-700">Dinesh Khatik's Focus</h4>
          <p className="text-xs text-slate-500 mb-2">Share of posts by category.</p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <RechartsTooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Competitor Stacked Bar */}
        <div className="dashboard-card lg:col-span-2">
          <div className="flex items-start justify-between">
            <div>
              <h4 className="text-lg font-bold mb-2 text-slate-700">Overall Topic Distribution</h4>
              <p className="text-xs text-slate-500 mb-6">Categorization of posts based on keyword NLP classification.</p>
            </div>
            {/* Info tooltip for General/Misc */}
            <div className="group relative flex items-center text-slate-400 hover:text-saffron-500 cursor-help">
              <InfoIcon size={18} className="mr-1" />
              <span className="text-xs font-medium">What is General/Misc?</span>
              <div className="absolute right-0 top-6 w-64 p-3 bg-slate-800 text-white text-xs rounded-lg shadow-xl opacity-0 group-hover:opacity-100 transition-opacity z-50 pointer-events-none">
                <strong>General/Misc</strong> includes posts that don't match specific domain keywords. These are typically daily greetings, festival wishes, personal updates, or general political statements without a specific policy focus.
              </div>
            </div>
          </div>
          
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={barData} margin={{ top: 0, right: 0, left: -20, bottom: 25 }}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="domain" interval={0} angle={-25} textAnchor="end" height={60} />
                <YAxis />
                <RechartsTooltip cursor={{fill: 'transparent'}} />
                <Legend verticalAlign="top" height={36} />
                <Bar dataKey="Dinesh K." stackId="a" fill="#ff6600" />
                <Bar dataKey="Somendra T." stackId="a" fill="#3b82f6" />
                <Bar dataKey="Atul P." stackId="a" fill="#10b981" />
                <Bar dataKey="Shahid M." stackId="a" fill="#8b5cf6" />
                <Bar dataKey="Ghulam Mohd" stackId="a" fill="#f43f5e" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}

function Sentiment({ data }) {
  const sentimentData = Object.keys(data)
    .filter(name => name !== 'General/Misc')
    .map(name => {
      const s = data[name].sentiment;
      const total = s.Positive + s.Negative + s.Neutral;
      if (total === 0) return null; // Filter out candidates with no sentiment data
      return {
        name: formatName(name),
        Positive: Number((s.Positive / total * 100).toFixed(1)),
        Neutral: Number((s.Neutral / total * 100).toFixed(1)),
        Negative: Number((s.Negative / total * 100).toFixed(1)),
        totalComments: total
      };
    })
    .filter(Boolean); // Remove nulls

  return (
    <div className="space-y-6 animate-fade-in">
      <h3 className="text-2xl font-bold text-slate-800">Public Sentiment Analysis</h3>
      
      <div className="dashboard-card">
        <h4 className="text-lg font-bold mb-2 text-slate-700">Sentiment Distribution (%)</h4>
        <p className="text-sm text-slate-500 mb-6">
          Powered by HuggingFace ML analysis on public comments. 
          <br/><span className="text-rose-500 font-medium">*Ghulam Mohd excluded due to having 0 comments in the dataset.</span>
        </p>
        
        <div className="h-96">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={sentimentData} layout="vertical" margin={{ top: 20, right: 30, left: 40, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
              <XAxis type="number" domain={[0, 100]} />
              <YAxis dataKey="name" type="category" interval={0} />
              <RechartsTooltip formatter={(value, name, props) => [`${value}%`, name]} />
              <Legend />
              <Bar dataKey="Positive" stackId="a" fill="#10b981" radius={[0, 0, 0, 0]} />
              <Bar dataKey="Neutral" stackId="a" fill="#94a3b8" radius={[0, 0, 0, 0]} />
              <Bar dataKey="Negative" stackId="a" fill="#ef4444" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

// Helper Components
function StatCard({ title, value, icon }) {
  return (
    <div className="glass-card flex items-center p-6">
      <div className="p-4 bg-slate-50 rounded-2xl shadow-inner mr-4">
        {icon}
      </div>
      <div>
        <p className="text-sm font-medium text-slate-500 uppercase tracking-wider">{title}</p>
        <p className="text-3xl font-bold text-slate-800 mt-1">{value}</p>
      </div>
    </div>
  );
}

export default App;
