import {Alert, Button, CircularProgress, MenuItem, Stack, TextField, Typography} from "@mui/material";
import {useEffect, useState} from "react";

import CustomTabPanel from './CustomTabPanel';
import {getApiErrorMessage, getRegistrationOptions, register} from "../../services/auth.js";


const SignUpPanel = ({value, onRegistered}) => {
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [surname, setSurname] = useState("");
    const [name, setName] = useState("");
    const [middleName, setMiddleName] = useState("");
    const [roleId, setRoleId] = useState("");
    const [companyId, setCompanyId] = useState("");
    const [options, setOptions] = useState({roles: [], companies: []});
    const [optionsLoading, setOptionsLoading] = useState(true);

    useEffect(() => {
        let isMounted = true;
        getRegistrationOptions()
            .then((registrationOptions) => {
                if (isMounted) {
                    setOptions(registrationOptions);
                }
            })
            .catch((err) => {
                if (isMounted) {
                    setError(getApiErrorMessage(err));
                }
            })
            .finally(() => {
                if (isMounted) {
                    setOptionsLoading(false);
                }
            });

        return () => {
            isMounted = false;
        };
    }, []);

    const handleSignUp = async (event) => {
        event.preventDefault();
        setError(null);
        setLoading(true);

        try {
            await register({
                email: email.trim(),
                password,
                first_name: name.trim(),
                middle_name: middleName.trim(),
                last_name: surname.trim(),
                role_id: Number(roleId),
                company_id: Number(companyId),
            });
            onRegistered({email: email.trim(), password});
        } catch (err) {
            setError(getApiErrorMessage(err));
        } finally {
            setLoading(false);
        }
    };

    const availableRoles = options.roles.filter((role) => role.slug !== "admin");
    const canRegister = !optionsLoading && availableRoles.length > 0 && options.companies.length > 0;

    return (
        <CustomTabPanel value={value} index={1} handleSubmit={handleSignUp}>
            <Typography component="h2" variant="h5" align="center" fontWeight="bold" sx={{mb: 2}}>
                Создание аккаунта
            </Typography>
            {error && <Alert severity="error" role="alert" sx={{mb: 2}}>{error}</Alert>}
            {!optionsLoading && (availableRoles.length === 0 || options.companies.length === 0) && !error && (
                <Alert severity="warning" sx={{mb: 2}}>
                    Регистрация пока недоступна: в системе нет доступных ролей или компаний.
                </Alert>
            )}
            <Stack spacing={2}>
                <TextField
                    label="Электронная почта"
                    type="email"
                    autoComplete="email"
                    required
                    value={email}
                    data-testid="email-input"
                    onChange={(event) => setEmail(event.target.value)}
                    fullWidth
                />
                <TextField
                    label="Фамилия"
                    autoComplete="family-name"
                    required
                    value={surname}
                    data-testid="surname-input"
                    onChange={(event) => setSurname(event.target.value)}
                    fullWidth
                />
                <TextField
                    label="Имя"
                    autoComplete="given-name"
                    required
                    value={name}
                    data-testid="name-input"
                    onChange={(event) => setName(event.target.value)}
                    fullWidth
                />
                <TextField
                    label="Отчество"
                    required
                    value={middleName}
                    data-testid="middlename-input"
                    onChange={(event) => setMiddleName(event.target.value)}
                    fullWidth
                />
                <TextField
                    label="Пароль"
                    type="password"
                    autoComplete="new-password"
                    required
                    value={password}
                    data-testid="password-input"
                    onChange={(event) => setPassword(event.target.value)}
                    fullWidth
                />
                <TextField
                    select
                    label="Роль"
                    required
                    value={roleId}
                    data-testid="role-input"
                    onChange={(event) => setRoleId(event.target.value)}
                    disabled={optionsLoading || availableRoles.length === 0}
                    fullWidth
                >
                    {availableRoles.map((role) => (
                        <MenuItem key={role.id} value={String(role.id)}>{role.name}</MenuItem>
                    ))}
                </TextField>
                <TextField
                    select
                    label="Компания"
                    required
                    value={companyId}
                    data-testid="company-input"
                    onChange={(event) => setCompanyId(event.target.value)}
                    disabled={optionsLoading || options.companies.length === 0}
                    fullWidth
                >
                    {options.companies.map((company) => (
                        <MenuItem key={company.id} value={String(company.id)}>{company.name}</MenuItem>
                    ))}
                </TextField>
                <Button
                    type="submit"
                    variant="contained"
                    disabled={loading || optionsLoading || !canRegister}
                    data-testid="submit-btn"
                    fullWidth
                    sx={{py: 1.25}}
                >
                    {loading ? (
                        <CircularProgress size={24} color="inherit" data-testid="circular-progress"/>
                    ) : "Зарегистрироваться"}
                </Button>
            </Stack>
        </CustomTabPanel>
    );
}

export default SignUpPanel;