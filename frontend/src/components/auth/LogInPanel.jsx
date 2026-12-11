import {useState} from "react";
import {Alert, Button, CircularProgress, Stack, TextField, Typography} from "@mui/material";

import CustomTabPanel from "./CustomTabPanel.jsx";
import {getApiErrorMessage} from "../../services/auth.js";
import {useAuth} from "../../contexts/useAuth.js";


const LogInPanel = ({value, initialCredentials, onAuthenticated}) => {
    const [error, setError] = useState(null);
    const [email, setEmail] = useState(initialCredentials?.email ?? "");
    const [password, setPassword] = useState(initialCredentials?.password ?? "");
    const [loading, setLoading] = useState(false);
    const {user, login} = useAuth();

    const handleLogIn = async (event) => {
        event.preventDefault();
        setError(null);
        setLoading(true);

        try {
            await login(email.trim(), password);
            onAuthenticated?.();
        } catch (err) {
            setError(getApiErrorMessage(err));
        } finally {
            setLoading(false);
        }
    };

    return (
        <CustomTabPanel value={value} index={0} handleSubmit={handleLogIn}>
            <Typography data-testid="form-header" component={"h1"} variant={"h5"} align={"center"} fontWeight={"bold"}>
                Вход
            </Typography>
            {error && <Alert severity="error" role="alert" sx={{mb: 2}}>{error}</Alert>}
            {user && (
                <Alert severity="success" role="status" sx={{mb: 2}}>
                    Вы вошли как {user.email}
                </Alert>
            )}
            <Stack spacing={2}>
                <TextField
                    label="Электронная почта"
                    type="email"
                    autoComplete="email"
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    data-testid="email-input"
                    required
                    fullWidth
                />
                <TextField
                    label="Пароль"
                    type="password"
                    autoComplete="current-password"
                    value={password}
                    data-testid="password-input"
                    required
                    onChange={(event) => setPassword(event.target.value)}
                    fullWidth
                />
                <Button
                    type="submit"
                    variant="contained"
                    disabled={loading}
                    data-testid="submit-btn"
                    fullWidth
                    sx={{py: 1.25}}
                >
                    {loading ? (
                        <CircularProgress data-testid="circular-progress" size={24} sx={{color: "inherit"}}/>
                    ) : "Войти"}
                </Button>
            </Stack>
        </CustomTabPanel>
    )
}

export default LogInPanel;