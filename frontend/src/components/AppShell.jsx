import {
    AppBar,
    Alert,
    Avatar,
    Box,
    Button,
    Chip,
    Container,
    Drawer,
    List,
    ListItemButton,
    ListItemIcon,
    ListItemText,
    Toolbar,
    Typography,
} from "@mui/material";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";
import LocationOnRoundedIcon from "@mui/icons-material/LocationOnRounded";
import LogoutRoundedIcon from "@mui/icons-material/LogoutRounded";
import PersonRoundedIcon from "@mui/icons-material/PersonRounded";
import TuneRoundedIcon from "@mui/icons-material/TuneRounded";
import {Link as RouterLink, useLocation} from "react-router-dom";
import {useAuth} from "../contexts/useAuth.js";
import {useState} from "react";
import {getApiErrorMessage} from "../services/auth.js";

const drawerWidth = 256;

const AppShell = ({children}) => {
    const {user, logout} = useAuth();
    const [logoutError, setLogoutError] = useState("");
    const location = useLocation();
    const activeProject = location.pathname === "/" || location.pathname.startsWith("/projects/");
    const fullName = [user?.first_name, user?.last_name].filter(Boolean).join(" ");
    const initials = fullName
        .split(/\s+/)
        .filter(Boolean)
        .map((part) => part[0])
        .join("")
        .slice(0, 2)
        .toUpperCase();
    const handleLogout = async () => {
        setLogoutError("");
        try {
            await logout();
        } catch (error) {
            setLogoutError(getApiErrorMessage(error));
        }
    };

    return (
        <Box sx={{minHeight: "100vh", color: "#17233c"}}>
            <AppBar
                position="fixed"
                elevation={0}
                sx={{
                    zIndex: (theme) => theme.zIndex.drawer + 1,
                    background: "linear-gradient(100deg, #4237b8 0%, #6857e8 52%, #327fe8 100%)",
                }}
            >
                <Toolbar sx={{minHeight: 72}}>
                    <Typography variant="h6" fontWeight={800} sx={{flexGrow: 1, letterSpacing: ".02em"}}>
                        DC <Box component="span" sx={{color: "#91f3e4"}}>SERVICE</Box>
                    </Typography>
                    <Chip
                        component={RouterLink}
                        to="/profile"
                        clickable
                        aria-label="Открыть профиль"
                        avatar={<Avatar sx={{bgcolor: "#ffd166", color: "#25304a", fontWeight: 800}}>{initials || "П"}</Avatar>}
                        label={fullName || user?.email || "Пользователь"}
                        sx={{
                            mr: 1.5,
                            color: "#fff",
                            backgroundColor: "rgba(255,255,255,.16)",
                            "& .MuiChip-avatar": {ml: .5},
                        }}
                    />
                    <Button
                        color="inherit"
                        startIcon={<LogoutRoundedIcon/>}
                        onClick={handleLogout}
                        sx={{fontWeight: 700}}
                    >
                        Выйти
                    </Button>
                </Toolbar>
                <Box
                    sx={{
                        display: {xs: "flex", md: "none"},
                        px: 2,
                        pb: 1,
                        borderTop: "1px solid rgba(255,255,255,.18)",
                    }}
                >
                    <Button component={RouterLink} to="/" color="inherit" size="small" startIcon={<FolderRoundedIcon/>}>
                        Проекты
                    </Button>
                    <Button color="inherit" size="small" startIcon={<LocationOnRoundedIcon/>} disabled>
                        Локации
                    </Button>
                    <Button component={RouterLink} to="/reference-data" color="inherit" size="small" startIcon={<TuneRoundedIcon/>}>
                        Справочники
                    </Button>
                    <Button component={RouterLink} to="/profile" color="inherit" size="small" startIcon={<PersonRoundedIcon/>}>
                        Профиль
                    </Button>
                </Box>
            </AppBar>
            <Drawer
                variant="permanent"
                sx={{
                    width: drawerWidth,
                    flexShrink: 0,
                    [`& .MuiDrawer-paper`]: {
                        width: drawerWidth,
                        boxSizing: "border-box",
                        top: 72,
                        height: "calc(100% - 72px)",
                        border: 0,
                        background: "rgba(255,255,255,.82)",
                        backdropFilter: "blur(18px)",
                        px: 1.5,
                    },
                    display: {xs: "none", md: "block"},
                }}
            >
                <List sx={{pt: 3}}>
                    <ListItemButton
                        component={RouterLink}
                        to="/"
                        selected={activeProject}
                        sx={{
                            borderRadius: 2,
                            py: 1.25,
                            color: activeProject ? "#5141ca" : "#65718a",
                            "&.Mui-selected": {backgroundColor: "#eeecff"},
                            "&.Mui-selected:hover": {backgroundColor: "#e5e2ff"},
                        }}
                    >
                        <ListItemIcon sx={{minWidth: 42, color: "inherit"}}>
                            <FolderRoundedIcon/>
                        </ListItemIcon>
                        <ListItemText
                            primary="Мои проекты"
                            slotProps={{primary: {sx: {fontWeight: 700}}}}
                        />
                    </ListItemButton>
                    <ListItemButton
                        disabled
                        sx={{borderRadius: 2, py: 1.25, mt: .5}}
                        title="Справочник локаций будет доступен в следующем разделе"
                    >
                        <ListItemIcon sx={{minWidth: 42}}>
                            <LocationOnRoundedIcon/>
                        </ListItemIcon>
                        <ListItemText
                            primary="Справочник локаций"
                            secondary="Скоро"
                            slotProps={{primary: {sx: {fontWeight: 600}}}}
                        />
                    </ListItemButton>
                    <ListItemButton
                        component={RouterLink}
                        to="/reference-data"
                        selected={location.pathname === "/reference-data"}
                        sx={{
                            borderRadius: 2,
                            py: 1.25,
                            mt: .5,
                            color: location.pathname === "/reference-data" ? "#5141ca" : "#65718a",
                            "&.Mui-selected": {backgroundColor: "#eeecff"},
                            "&.Mui-selected:hover": {backgroundColor: "#e5e2ff"},
                        }}
                    >
                        <ListItemIcon sx={{minWidth: 42, color: "inherit"}}>
                            <TuneRoundedIcon/>
                        </ListItemIcon>
                        <ListItemText
                            primary="Критерии и оценки"
                            slotProps={{primary: {sx: {fontWeight: 700}}}}
                        />
                    </ListItemButton>
                    <ListItemButton
                        component={RouterLink}
                        to="/profile"
                        selected={location.pathname === "/profile"}
                        sx={{
                            borderRadius: 2,
                            py: 1.25,
                            mt: .5,
                            color: location.pathname === "/profile" ? "#5141ca" : "#65718a",
                            "&.Mui-selected": {backgroundColor: "#eeecff"},
                            "&.Mui-selected:hover": {backgroundColor: "#e5e2ff"},
                        }}
                    >
                        <ListItemIcon sx={{minWidth: 42, color: "inherit"}}>
                            <PersonRoundedIcon/>
                        </ListItemIcon>
                        <ListItemText
                            primary="Профиль"
                            slotProps={{primary: {sx: {fontWeight: 700}}}}
                        />
                    </ListItemButton>
                </List>
                <Box sx={{mt: "auto", px: 1.5, py: 2.5}}>
                    <Typography variant="caption" color="text.secondary">
                        Распределительные центры
                    </Typography>
                    <Typography variant="body2" fontWeight={700} color="#5141ca">
                        Пространственные решения
                    </Typography>
                </Box>
            </Drawer>
            <Box
                component="main"
                sx={{
                    ml: {md: `${drawerWidth}px`},
                    pt: {xs: "120px", md: "72px"},
                    minHeight: "100vh",
                }}
            >
                <Container maxWidth="xl" sx={{py: {xs: 3, md: 5}, px: {xs: 2, sm: 3, lg: 5}}}>
                    {logoutError && <Alert severity="error" sx={{mb: 2}}>{logoutError}</Alert>}
                    {children}
                </Container>
            </Box>
        </Box>
    );
};

export default AppShell;
