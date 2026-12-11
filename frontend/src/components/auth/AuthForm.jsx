import {useState} from "react";
import {Alert, Box, Container, Paper, Tab, Tabs, Typography} from "@mui/material";

import LogInPanel from "./LogInPanel.jsx";
import SignUpPanel from "./SignUpPanel.jsx";


const AuthForm = () => {
    const [value, setValue] = useState(0);
    const [notice, setNotice] = useState("");
    const [registeredCredentials, setRegisteredCredentials] = useState(null);

    const handleChange = (event, newValue) => {
        setValue(newValue);
        setNotice("");
        if (newValue !== 0) {
            setRegisteredCredentials(null);
        }
    };

    return (
        <Container
            component="main"
            maxWidth="xs"
            sx={{minHeight: "100vh", display: "flex", alignItems: "center", py: 4}}
        >
            <Paper
                elevation={12}
                sx={{
                    width: "100%",
                    p: {xs: 2.5, sm: 4},
                    borderRadius: 4,
                    border: "1px solid rgba(255,255,255,.8)",
                    background: "linear-gradient(145deg, #fff 20%, #f6f7ff 100%)",
                    boxShadow: "0 24px 70px rgba(67, 83, 160, .2)",
                }}
            >
                <Box sx={{mb: 3, textAlign: "center"}}>
                    <Typography component="h1" variant="h4" fontWeight={700} gutterBottom>
                        Добро пожаловать
                    </Typography>
                    <Typography color="text.secondary">
                        Войдите или создайте аккаунт, чтобы продолжить
                    </Typography>
                </Box>
                <Tabs
                    value={value}
                    onChange={handleChange}
                    variant="fullWidth"
                    aria-label="Вход и регистрация"
                    sx={{
                        "& .MuiTab-root": {fontWeight: 700},
                        "& .MuiTabs-indicator": {height: 4, borderRadius: 4, backgroundColor: "#6857e8"},
                    }}
                >
                    <Tab id="auth-tab-login" aria-controls="auth-panel-login" label="Вход"/>
                    <Tab id="auth-tab-signup" aria-controls="auth-panel-signup" label="Регистрация"/>
                </Tabs>
                {notice && <Alert severity="success" sx={{mt: 2}}>{notice}</Alert>}
                <SignUpPanel
                    value={value}
                    onRegistered={(credentials) => {
                        setRegisteredCredentials(credentials);
                        setNotice("Аккаунт создан. Проверьте данные и войдите в систему.");
                        setValue(0);
                    }}
                />
                <LogInPanel
                    key={registeredCredentials?.email ?? "login-form"}
                    value={value}
                    initialCredentials={registeredCredentials}
                    onAuthenticated={() => setRegisteredCredentials(null)}
                />
            </Paper>
        </Container>
    );
};

export default AuthForm;
