import {BrowserRouter, Navigate, Outlet, Route, Routes} from "react-router-dom";
import {CssBaseline, ThemeProvider, createTheme} from "@mui/material";
import {AuthProvider} from "./contexts/auth.jsx";
import {useAuth} from "./contexts/useAuth.js";
import AuthPage from "./pages/AuthPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import ProjectWorkspacePage from "./pages/ProjectWorkspacePage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";
import ProjectSettingsPage from "./pages/ProjectSettingsPage.jsx";
import ReferenceDataPage from "./pages/ReferenceDataPage.jsx";
import EvaluationMatrixPage from "./pages/EvaluationMatrixPage.jsx";

const RequireAuth = () => {
  const {user} = useAuth();

  if (!user) {
    return <Navigate to="/login" replace/>;
  }
  return <Outlet/>;
};

const theme = createTheme({
  palette: {
    primary: {main: "#6254df", dark: "#493cc3", light: "#9187f4"},
    secondary: {main: "#12aeb8", dark: "#087f8b", light: "#70e0d1"},
    background: {default: "#eef4ff", paper: "#ffffff"},
  },
  shape: {borderRadius: 10},
  typography: {fontFamily: "Inter, system-ui, Avenir, Helvetica, Arial, sans-serif"},
});

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <ThemeProvider theme={theme}>
          <CssBaseline/>
          <Routes>
            <Route path="/login" element={<LoginRoute/>}/>
            <Route element={<RequireAuth/>}>
              <Route path="/" element={<DashboardPage/>}/>
              <Route path="/projects/:projectId" element={<ProjectWorkspacePage/>}/>
              <Route path="/projects/:projectId/settings" element={<ProjectSettingsPage/>}/>
              <Route path="/projects/:projectId/evaluations" element={<EvaluationMatrixPage/>}/>
              <Route path="/reference-data" element={<ReferenceDataPage/>}/>
              <Route path="/profile" element={<ProfilePage/>}/>
            </Route>
            <Route path="*" element={<Navigate to="/" replace/>}/>
          </Routes>
        </ThemeProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

const LoginRoute = () => {
  const {user} = useAuth();
  return user ? <Navigate to="/" replace/> : <AuthPage/>;
};

export default App;
