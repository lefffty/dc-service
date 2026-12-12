import {useEffect, useState} from "react";
import {
    Alert,
    Box,
    Breadcrumbs,
    Button,
    Card,
    CardContent,
    CircularProgress,
    Link,
    Paper,
    Stack,
    Step,
    StepLabel,
    Stepper,
    Typography,
} from "@mui/material";
import ChecklistRoundedIcon from "@mui/icons-material/ChecklistRounded";
import GridViewRoundedIcon from "@mui/icons-material/GridViewRounded";
import EmojiEventsRoundedIcon from "@mui/icons-material/EmojiEventsRounded";
import {Link as RouterLink, useLocation, useParams} from "react-router-dom";
import AppShell from "../components/AppShell.jsx";
import {useAuth} from "../contexts/useAuth.js";
import {getProject, getProjectApiErrorMessage} from "../services/projects.js";

const stages = [
    {
        title: "Критерии",
        description: "Задайте типы критериев и их веса для оценки площадок.",
        icon: <ChecklistRoundedIcon/>,
    },
    {
        title: "Оценки",
        description: "Сопоставьте локации и критерии с помощью экспертных оценок.",
        icon: <GridViewRoundedIcon/>,
    },
    {
        title: "Результаты",
        description: "Изучите рейтинг и сравните перспективные локации.",
        icon: <EmojiEventsRoundedIcon/>,
    },
];

const ProjectWorkspacePage = () => {
    const {projectId} = useParams();
    const location = useLocation();
    const {token} = useAuth();
    const [project, setProject] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {
        let isMounted = true;
        getProject(projectId, token)
            .then((projectData) => {
                if (isMounted) {
                    setProject(projectData);
                }
            })
            .catch((requestError) => {
                if (isMounted) {
                    setError(getProjectApiErrorMessage(requestError));
                }
            });
        return () => {
            isMounted = false;
        };
    }, [projectId, token]);

    return (
        <AppShell>
            <Stack spacing={3}>
                <Breadcrumbs aria-label="Навигация">
                    <Link component={RouterLink} to="/" underline="hover" color="inherit">
                        Мои проекты
                    </Link>
                    <Typography color="text.primary">{project?.name || "Проект"}</Typography>
                </Breadcrumbs>
                {error && <Alert severity="error">{error}</Alert>}
                {!project && !error ? (
                    <Box sx={{display: "grid", placeItems: "center", py: 10}}>
                        <CircularProgress/>
                    </Box>
                ) : project ? (
                    <>
                        <Paper
                            sx={{
                                p: {xs: 3, md: 4},
                                color: "#fff",
                                borderRadius: 4,
                                background: "linear-gradient(110deg,#493cc3,#327fe8)",
                            }}
                        >
                            <Typography variant="overline" sx={{color: "#bff7ef", letterSpacing: ".12em", fontWeight: 800}}>
                                ПРОЕКТ №{project.id}
                            </Typography>
                            <Typography variant="h3" fontWeight={800} sx={{fontSize: {xs: 28, md: 38}, mt: .5}}>
                                {project.name}
                            </Typography>
                            <Typography sx={{mt: 1, color: "rgba(255,255,255,.84)"}}>
                                Путь от критериев выбора до оптимального рейтинга локаций
                            </Typography>
                        </Paper>
                        <Box>
                            {location.state?.criteriaSaved && (
                                <Alert severity="success" sx={{mb: 2}}>
                                    Настройки критериев сохранены. Страница ввода оценок будет добавлена следующим этапом.
                                </Alert>
                            )}
                            <Typography variant="h5" fontWeight={800} sx={{mb: 3}}>
                                Этапы анализа
                            </Typography>
                            <Stepper activeStep={location.search.includes("stage=evaluations") ? 1 : 0} alternativeLabel sx={{mb: 3}}>
                                {stages.map((stage) => (
                                    <Step key={stage.title}>
                                        <StepLabel>{stage.title}</StepLabel>
                                    </Step>
                                ))}
                            </Stepper>
                            <Box sx={{display: "grid", gridTemplateColumns: {xs: "1fr", md: "repeat(3, 1fr)"}, gap: 2}}>
                                {stages.map((stage, index) => (
                                    <Card key={stage.title} sx={{borderRadius: 3, border: "1px solid #e8eaff"}}>
                                        <CardContent sx={{p: 2.5}}>
                                            <Stack direction="row" spacing={1.5} sx={{alignItems: "center"}}>
                                                <Box sx={{display: "grid", placeItems: "center", width: 44, height: 44, borderRadius: 2, color: "#5b50d6", backgroundColor: "#efedff"}}>
                                                    {stage.icon}
                                                </Box>
                                                <Typography variant="h6" fontWeight={750}>
                                                    {index + 1}. {stage.title}
                                                </Typography>
                                            </Stack>
                                            <Typography color="text.secondary" sx={{mt: 2, minHeight: 48}}>
                                                {stage.description}
                                            </Typography>
                                            {index === 0 ? (
                                                <Button
                                                    component={RouterLink}
                                                    to={`/projects/${project.id}/settings`}
                                                    variant="contained"
                                                    sx={{mt: 1.5, textTransform: "none"}}
                                                >
                                                    Настроить критерии
                                                </Button>
                                            ) : index === 1 ? (
                                                <Button
                                                    component={RouterLink}
                                                    to={`/projects/${project.id}/evaluations`}
                                                    variant="contained"
                                                    sx={{mt: 1.5, textTransform: "none"}}
                                                >
                                                    Ввести экспертные оценки
                                                </Button>
                                            ) : (
                                                <Button disabled sx={{mt: 1.5, textTransform: "none"}}>
                                                    Раздел будет доступен позже
                                                </Button>
                                            )}
                                        </CardContent>
                                    </Card>
                                ))}
                            </Box>
                        </Box>
                    </>
                ) : null}
            </Stack>
        </AppShell>
    );
};

export default ProjectWorkspacePage;
