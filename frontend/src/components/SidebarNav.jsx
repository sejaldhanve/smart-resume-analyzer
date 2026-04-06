import { NavLink } from 'react-router-dom';
import { Home, FileText, Briefcase, GitBranch, Cloud, Settings } from 'lucide-react';
import { useAppContext } from '../context/AppContext';

const SidebarNav = () => {
  const { resumeData } = useAppContext();
  
  const navItems = [
    { name: 'Upload', path: '/', icon: Home },
    { name: 'Analysis', path: '/analysis', icon: FileText, disabled: !resumeData },
    { name: 'Job Matches', path: '/matches', icon: Briefcase, disabled: !resumeData },
    { name: 'GitHub Insights', path: '/github', icon: GitBranch, disabled: !resumeData?.base_features?.github_verified_skills },
    { name: 'Cloud History', path: '/history', icon: Cloud },
  ];

  return (
    <div className="w-64 h-screen bg-white border-r border-gray-200 flex flex-col fixed left-0 top-0">
      <div className="p-6">
        <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
          <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
            <span className="text-white text-sm">M</span>
          </div>
          Matcher.AI
        </h1>
      </div>
      
      <nav className="flex-1 px-4 space-y-1 mt-4">
        {navItems.map((item) => (
          item.disabled ? (
            <div key={item.name} className="flex items-center gap-3 px-4 py-3 text-sm font-medium text-gray-400 rounded-lg cursor-not-allowed">
              <item.icon className="w-5 h-5 opacity-50" />
              {item.name}
            </div>
          ) : (
            <NavLink
              key={item.name}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 text-sm font-medium rounded-lg transition-colors ${
                  isActive 
                    ? 'bg-indigo-50 text-primary' 
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                }`
              }
            >
              <item.icon className="w-5 h-5" />
              {item.name}
            </NavLink>
          )
        ))}
      </nav>

      <div className="p-4 border-t border-gray-200">
        <button className="flex items-center gap-3 px-4 py-3 text-sm font-medium text-gray-600 rounded-lg transition-colors hover:bg-gray-50 hover:text-gray-900 w-full">
          <Settings className="w-5 h-5" />
          Settings
        </button>
      </div>
    </div>
  );
};

export default SidebarNav;
