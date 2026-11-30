import RoutesFile from "./routes";
import { AuthProvider } from "./context/AuthContext";

function App() {
  return (
    <AuthProvider>
      <RoutesFile />
    </AuthProvider>
  );
}

export default App;
