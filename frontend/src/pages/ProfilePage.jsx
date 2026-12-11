import {useEffect, useState} from "react";
import {
    Alert,
    Avatar,
    Box,
    Breadcrumbs,
    Button,
    Card,
    CardContent,
    CircularProgress,
    Divider,
    Link,
    Stack,
    TextField,
    Typography,
} from "@mui/material";
import EditRoundedIcon from "@mui/icons-material/EditRounded";
import SaveRoundedIcon from "@mui/icons-material/SaveRounded";
import {Link as RouterLink} from "react-router-dom";
import AppShell from "../components/AppShell.jsx";
import {useAuth} from "../contexts/useAuth.js";
import {
    getProfile,
    getProfileApiErrorMessage,
    updateProfile,
} from "../services/profile.js";

const getFullName = (profile) => (
    [profile.first_name, profile.middle_name, profile.last_name].filter(Boolean).join(" ")
);

const ProfilePage = () => {
    const {token, updateUser} = useAuth();
    const [profile, setProfile] = useState(null);
    const [form, setForm] = useState(null);
    const [editing, setEditing] = useState(false);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [notice, setNotice] = useState("");

    useEffect(() => {
        let isMounted = true;
        getProfile(token)
            .then((profileData) => {
                if (isMounted) {
                    setProfile(profileData);
                    setForm({
                        first_name: profileData.first_name,
                        middle_name: profileData.middle_name,
                        last_name: profileData.last_name,
                        email: profileData.email,
                    });
                    updateUser(profileData);
                }
            })
            .catch((requestError) => {
                if (isMounted) {
                    setError(getProfileApiErrorMessage(requestError));
                }
            })
            .finally(() => {
                if (isMounted) {
                    setLoading(false);
                }
            });

        return () => {
            isMounted = false;
        };
    }, [token, updateUser]);

    const handleEdit = () => {
        setForm({
            first_name: profile.first_name,
            middle_name: profile.middle_name,
            last_name: profile.last_name,
            email: profile.email,
        });
        setNotice("");
        setError("");
        setEditing(true);
    };

    const handleCancel = () => {
        setForm({
            first_name: profile.first_name,
            middle_name: profile.middle_name,
            last_name: profile.last_name,
            email: profile.email,
        });
        setError("");
        setEditing(false);
    };

    const handleSubmit = async (event) => {
        event.preventDefault();
        setSaving(true);
        setError("");
        setNotice("");
        try {
            const updatedProfile = await updateProfile({
                first_name: form.first_name.trim(),
                middle_name: form.middle_name.trim(),
                last_name: form.last_name.trim(),
                email: form.email.trim(),
            }, token);
            setProfile(updatedProfile);
            setForm({
                first_name: updatedProfile.first_name,
                middle_name: updatedProfile.middle_name,
                last_name: updatedProfile.last_name,
                email: updatedProfile.email,
            });
            updateUser(updatedProfile);
            setEditing(false);
            setNotice("Данные профиля сохранены.");
        } catch (requestError) {
            setError(getProfileApiErrorMessage(requestError));
        } finally {
            setSaving(false);
        }
    };

    const handleFieldChange = (event) => {
        setForm((current) => ({...current, [event.target.name]: event.target.value}));
    };

    return (
        <AppShell>
            <Stack spacing={3} sx={{maxWidth: 900, mx: "auto"}}>
                <Breadcrumbs aria-label="Навигация">
                    <Link component={RouterLink} to="/" underline="hover" color="inherit">
                        Мои проекты
                    </Link>
                    <Typography color="text.primary">Профиль</Typography>
                </Breadcrumbs>

                <Card sx={{borderRadius: 4, overflow: "hidden", border: "1px solid #e8eaff", boxShadow: "0 16px 42px rgba(69,83,147,.11)"}}>
                    <Box
                        sx={{
                            px: {xs: 3, md: 4},
                            py: 3,
                            color: "#fff",
                            background: "linear-gradient(110deg,#493cc3 0%,#6b58e8 52%,#239bd1 100%)",
                        }}
                    >
                        <Stack direction="row" spacing={2} sx={{alignItems: "center"}}>
                            <Avatar sx={{width: 58, height: 58, bgcolor: "#ffd166", color: "#25304a", fontSize: 22, fontWeight: 800}}>
                                {profile ? getFullName(profile).split(/\s+/).map((part) => part[0]).slice(0, 2).join("").toUpperCase() : "П"}
                            </Avatar>
                            <Box>
                                <Typography variant="overline" sx={{letterSpacing: ".12em", color: "#bff7ef", fontWeight: 800}}>
                                    ЛИЧНЫЕ ДАННЫЕ
                                </Typography>
                                <Typography variant="h4" fontWeight={800} sx={{fontSize: {xs: 25, md: 32}}}>
                                    Профиль пользователя
                                </Typography>
                            </Box>
                        </Stack>
                    </Box>

                    <CardContent sx={{p: {xs: 2.5, md: 4}}}>
                        {error && <Alert severity="error" sx={{mb: 2.5}}>{error}</Alert>}
                        {notice && <Alert severity="success" sx={{mb: 2.5}}>{notice}</Alert>}
                        {loading ? (
                            <Box sx={{display: "grid", placeItems: "center", py: 7}}>
                                <CircularProgress/>
                            </Box>
                        ) : profile && (
                            <>
                                <Stack
                                    direction={{xs: "column", sm: "row"}}
                                    spacing={2}
                                    sx={{alignItems: {xs: "stretch", sm: "center"}, justifyContent: "space-between", mb: 3}}
                                >
                                    <Box>
                                        <Typography variant="h5" fontWeight={800}>
                                            {getFullName(profile)}
                                        </Typography>
                                        <Typography color="text.secondary" sx={{mt: .5}}>
                                            {profile.email}
                                        </Typography>
                                    </Box>
                                    {!editing && (
                                        <Button
                                            variant="contained"
                                            startIcon={<EditRoundedIcon/>}
                                            onClick={handleEdit}
                                            sx={{textTransform: "none", fontWeight: 700}}
                                        >
                                            Редактировать профиль
                                        </Button>
                                    )}
                                </Stack>

                                {editing ? (
                                    <Box component="form" onSubmit={handleSubmit}>
                                        <Box sx={{display: "grid", gridTemplateColumns: {xs: "1fr", sm: "repeat(2, 1fr)"}, gap: 2}}>
                                            <TextField
                                                label="Имя"
                                                name="first_name"
                                                value={form.first_name}
                                                onChange={handleFieldChange}
                                                required
                                                fullWidth
                                            />
                                            <TextField
                                                label="Фамилия"
                                                name="last_name"
                                                value={form.last_name}
                                                onChange={handleFieldChange}
                                                required
                                                fullWidth
                                            />
                                            <TextField
                                                label="Отчество"
                                                name="middle_name"
                                                value={form.middle_name}
                                                onChange={handleFieldChange}
                                                required
                                                fullWidth
                                            />
                                            <TextField
                                                label="Электронная почта"
                                                name="email"
                                                type="email"
                                                autoComplete="email"
                                                value={form.email}
                                                onChange={handleFieldChange}
                                                required
                                                fullWidth
                                            />
                                        </Box>
                                        <Stack direction="row" spacing={1.5} sx={{justifyContent: "flex-end", mt: 3}}>
                                            <Button onClick={handleCancel} disabled={saving}>Отмена</Button>
                                            <Button
                                                type="submit"
                                                variant="contained"
                                                startIcon={saving ? <CircularProgress size={18} color="inherit"/> : <SaveRoundedIcon/>}
                                                disabled={saving}
                                            >
                                                Сохранить
                                            </Button>
                                        </Stack>
                                    </Box>
                                ) : (
                                    <>
                                        <Divider sx={{mb: 2.5}}/>
                                        <Box sx={{display: "grid", gridTemplateColumns: {xs: "1fr", sm: "repeat(2, 1fr)"}, gap: 2}}>
                                            <ProfileValue label="Имя" value={profile.first_name}/>
                                            <ProfileValue label="Фамилия" value={profile.last_name}/>
                                            <ProfileValue label="Отчество" value={profile.middle_name}/>
                                            <ProfileValue label="Электронная почта" value={profile.email}/>
                                            <ProfileValue label="Роль" value={profile.role?.name}/>
                                            <ProfileValue label="Компания" value={profile.company?.name}/>
                                        </Box>
                                    </>
                                )}
                            </>
                        )}
                    </CardContent>
                </Card>
            </Stack>
        </AppShell>
    );
};

const ProfileValue = ({label, value}) => (
    <Box sx={{p: 2, borderRadius: 2.5, backgroundColor: "#f5f6ff"}}>
        <Typography variant="caption" color="text.secondary" fontWeight={700}>
            {label}
        </Typography>
        <Typography variant="body1" fontWeight={650} sx={{mt: .5, overflowWrap: "anywhere"}}>
            {value || "—"}
        </Typography>
    </Box>
);

export default ProfilePage;
