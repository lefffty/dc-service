import {useEffect, useState} from "react";
import {
    Alert,
    Box,
    Button,
    CircularProgress,
    Dialog,
    DialogActions,
    DialogTitle,
    Fab,
    Paper,
    Stack,
    Typography,
} from "@mui/material";
import AddRoundedIcon from "@mui/icons-material/AddRounded";
import FolderRoundedIcon from "@mui/icons-material/FolderRounded";
import {useAuth} from "../contexts/useAuth.js";
import AppShell from "../components/AppShell.jsx";
import CreateProjectDialog from "../components/projects/CreateProjectDialog.jsx";
import ProjectCard from "../components/projects/ProjectCard.jsx";
import {
    createProject,
    deleteProject,
    getProjectApiErrorMessage,
    getProjects,
} from "../services/projects.js";

const DashboardPage = () => {
    const {user, token} = useAuth();
    const [projects, setProjects] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [dialogOpen, setDialogOpen] = useState(false);
    const [projectToDelete, setProjectToDelete] = useState(null);
    const [deleting, setDeleting] = useState(false);

    useEffect(() => {
        let isMounted = true;
        const loadProjects = async () => {
            try {
                const userProjects = await getProjects(user?.company?.id, token);
                if (isMounted) {
                    setProjects(userProjects);
                    setError("");
                }
            } catch (requestError) {
                if (isMounted) {
                    setError(getProjectApiErrorMessage(requestError));
                }
            } finally {
                if (isMounted) {
                    setLoading(false);
                }
            }
        };
        loadProjects();
        return () => {
            isMounted = false;
        };
    }, [user, token]);

    const handleCreate = async (name) => {
        const project = await createProject(
            {name, company_id: user.company.id},
            token,
        );
        setProjects((current) => [...current, project]);
    };

    const handleDelete = async () => {
        if (!projectToDelete) {
            return;
        }
        setDeleting(true);
        try {
            await deleteProject(projectToDelete.id, token);
            setProjects((current) => current.filter((project) => project.id !== projectToDelete.id));
            setProjectToDelete(null);
            setError("");
        } catch (requestError) {
            setError(getProjectApiErrorMessage(requestError));
        } finally {
            setDeleting(false);
        }
    };

    return (
        <AppShell>
            <Stack spacing={4}>
                <Paper
                    sx={{
                        p: {xs: 3, md: 4},
                        borderRadius: 4,
                        color: "#fff",
                        overflow: "hidden",
                        position: "relative",
                        background: "linear-gradient(110deg,#493cc3 0%,#6b58e8 48%,#239bd1 100%)",
                        boxShadow: "0 18px 42px rgba(79, 74, 190, .23)",
                    }}
                >
                    <Box sx={{position: "relative", zIndex: 1, maxWidth: 620}}>
                        <Typography variant="overline" sx={{letterSpacing: ".14em", color: "#bff7ef", fontWeight: 800}}>
                            ПЛАНИРУЙТЕ С УВЕРЕННОСТЬЮ
                        </Typography>
                        <Typography variant="h3" fontWeight={800} sx={{fontSize: {xs: 30, md: 40}, mt: .5}}>
                            Добро пожаловать{user?.first_name ? `, ${user.first_name}` : ""}
                        </Typography>
                        <Typography sx={{mt: 1.25, color: "rgba(255,255,255,.84)", maxWidth: 560}}>
                            Создавайте проекты, сравнивайте локации и находите оптимальное место для распределительного центра.
                        </Typography>
                    </Box>
                    <FolderRoundedIcon
                        sx={{
                            position: "absolute",
                            right: {xs: -10, md: 44},
                            bottom: -34,
                            fontSize: {xs: 150, md: 220},
                            opacity: .14,
                            transform: "rotate(-12deg)",
                        }}
                    />
                </Paper>

                <Box>
                    <Stack
                        direction={{xs: "column", sm: "row"}}
                        spacing={2}
                        sx={{
                            alignItems: {xs: "flex-start", sm: "center"},
                            justifyContent: "space-between",
                            mb: 2.5,
                        }}
                    >
                        <Box>
                            <Typography variant="h4" fontWeight={800} sx={{fontSize: {xs: 25, md: 30}}}>
                                Мои проекты
                            </Typography>
                            <Typography color="text.secondary" sx={{mt: .5}}>
                                Управляйте расчетами и анализом локаций вашей компании
                            </Typography>
                        </Box>
                        <Button
                            variant="contained"
                            startIcon={<AddRoundedIcon/>}
                            onClick={() => setDialogOpen(true)}
                            sx={{
                                display: {xs: "none", sm: "inline-flex"},
                                borderRadius: 2.5,
                                px: 2.5,
                                py: 1.25,
                                textTransform: "none",
                                fontWeight: 750,
                                background: "linear-gradient(95deg,#6254df,#438be8)",
                                boxShadow: "0 8px 18px rgba(95, 83, 220, .22)",
                            }}
                        >
                            Создать проект
                        </Button>
                    </Stack>

                    {error && <Alert severity="error" sx={{mb: 2}}>{error}</Alert>}

                    {loading ? (
                        <Box sx={{display: "grid", placeItems: "center", py: 9}}>
                            <CircularProgress/>
                        </Box>
                    ) : projects.length > 0 ? (
                        <Box sx={{display: "grid", gridTemplateColumns: {xs: "1fr", sm: "repeat(2, 1fr)", xl: "repeat(3, 1fr)"}, gap: 2.5}}>
                            {projects.map((project) => (
                                <ProjectCard key={project.id} project={project} onDelete={setProjectToDelete}/>
                            ))}
                        </Box>
                    ) : !error ? (
                        <Paper
                            variant="outlined"
                            sx={{
                                py: {xs: 5, md: 8},
                                px: 3,
                                textAlign: "center",
                                borderRadius: 4,
                                borderStyle: "dashed",
                                borderColor: "#c9cff5",
                                background: "rgba(255,255,255,.68)",
                            }}
                        >
                            <FolderRoundedIcon sx={{fontSize: 54, color: "#7568e9"}}/>
                            <Typography variant="h6" fontWeight={750} sx={{mt: 1}}>
                                Здесь появятся ваши проекты
                            </Typography>
                            <Typography color="text.secondary" sx={{mt: .5, mb: 2.5}}>
                                Создайте первый проект, чтобы начать анализировать потенциальные локации.
                            </Typography>
                            <Button variant="contained" startIcon={<AddRoundedIcon/>} onClick={() => setDialogOpen(true)}>
                                Создать первый проект
                            </Button>
                        </Paper>
                    ) : null}
                </Box>
            </Stack>

            <Fab
                color="primary"
                aria-label="Создать проект"
                onClick={() => setDialogOpen(true)}
                sx={{
                    display: {xs: "flex", sm: "none"},
                    position: "fixed",
                    right: 24,
                    bottom: 24,
                    background: "linear-gradient(135deg,#6254df,#438be8)",
                }}
            >
                <AddRoundedIcon/>
            </Fab>

            <CreateProjectDialog
                open={dialogOpen}
                onClose={() => setDialogOpen(false)}
                onCreate={handleCreate}
            />
            <Dialog open={Boolean(projectToDelete)} onClose={() => !deleting && setProjectToDelete(null)}>
                <DialogTitle>
                    Удалить проект «{projectToDelete?.name}»?
                </DialogTitle>
                <DialogActions sx={{px: 3, pb: 2}}>
                    <Button onClick={() => setProjectToDelete(null)} disabled={deleting}>Отмена</Button>
                    <Button color="error" variant="contained" onClick={handleDelete} disabled={deleting}>
                        {deleting ? "Удаление..." : "Удалить"}
                    </Button>
                </DialogActions>
            </Dialog>
        </AppShell>
    );
};

export default DashboardPage;
