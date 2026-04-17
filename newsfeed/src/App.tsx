import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

import './App.css';
import { Feed } from './Feed/Feed';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Feed />
    </QueryClientProvider>
  );
}

export default App;
