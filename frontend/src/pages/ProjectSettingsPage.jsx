import {useEffect, useState} from "react";
import {
    Alert,
    Box,
    Breadcrumbs,
    Button,
    CircularProgress,
    Link,
    Paper,
    Stack,
    Step,
    StepLabel,
    Stepper,
    Typography,
} from "@mui/material";
import ArrowBackRoundedIcon from "@mui/icons-material/ArrowBackRounded";
import SaveRoundedIcon from "@mui/icons-material/SaveRounded";
import {Link as RouterLink, useNavigate, useParams} from "react-router-dom";
import AppShell from "../components/AppShell.jsx";
import CriteriaTable from "../components/project-settings/CriteriaTable.jsx";
import {useAuth} from "../contexts/useAuth.js";
import {
    getProject,
    getProjectApiErrorMessage,
    getProjectSettings,
    getWeightOptions,
    updateProjectSettings,
} from "../services/projects.js";

const steps = ["Критерии", "Оценки", "Результаты"];

const ProjectSettingsPage = () => {
    const {projectId} = useParams();
    const navigate = useNavigate();
    const {token} = useAuth();
    const [project, setProject] = useState(null);
    const [criteria, setCriteria] = useState([]);
    const [evaluations, setEvaluations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
        let isMounted = true;
        Promise.all([
            getProject(projectId, token),
            getProjectSettings(projectId, token),
            getWeightOptions(token),
        ])
            .then(([projectData, projectSettings, weightOptions]) => {
                if (!isMounted) {
                    return;
                }
                setProject(projectData);
                setCriteria(projectSettings);
                setEvaluations(
                    [...weightOptions].sort((a, b) => a.median_value - b.median_value),
                );
            })
            .catch((requestError) => {
                if (isMounted) {
                    setError(getProjectApiErrorMessage(requestError));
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
    }, [projectId, token]);

    const handleTypeChange = (criterionId, criterionType) => {
        setCriteria((current) => current.map((criterion) => (
            criterion.criterion_id === criterionId
                ? {...criterion, criterion_type: criterionType}
                : criterion
        )));
    };

    const handleWeightChange = (criterionId, weightId) => {
        setCriteria((current) => current.map((criterion) => (
            criterion.criterion_id === criterionId
                ? {...criterion, weight_id: weightId}
                : criterion
        )));
    };

    const handleSave = async () => {
        if (!criteria.length) {
            setError("В системе пока нет критериев для настройки.");
            return;
        }
        if (!evaluations.length) {
            setError("В системе пока нет вариантов нечётких весов.");
            return;
        }
        const missingWeights = criteria.filter((criterion) => !criterion.weight_id);
        if (missingWeights.length) {
            setError(`Выберите вес для всех критериев. Осталось: ${missingWeights.length}.`);
            return;
        }

        setSaving(true);
        setError("");
        try {
            await updateProjectSettings(
                projectId,
                criteria.map((criterion) => ({
                    criterion_id: criterion.criterion_id,
                    weight_id: criterion.weight_id,
                    criterion_type: criterion.criterion_type,
                })),
                token,
            );
            navigate(`/projects/${projectId}?stage=evaluations`, {
                state: {criteriaSaved: true},
            });
        } catch (requestError) {
            setError(getProjectApiErrorMessage(requestError));
        } finally {
            setSaving(false);
        }
    };

    return (
        <AppShell>
            <Stack spacing={3}>
                <Breadcrumbs aria-label="Навигация">
                    <Link component={RouterLink} to="/" underline="hover" color="inherit">
                        Мои проекты
                    </Link>
                    <Link component={RouterLink} to={`/projects/${projectId}`} underline="hover" color="inherit">
                        {project?.name || "Проект"}
                    </Link>
                    <Typography color="text.primary">Критерии и веса</Typography>
                </Breadcrumbs>

                <Paper
                    sx={{
                        p: {xs: 2.5, md: 3.5},
                        borderRadius: 4,
                        color: "#fff",
                        background: "linear-gradient(110deg,#493cc3 0%,#6b58e8 52%,#239bd1 100%)",
                        boxShadow: "0 16px 38px rgba(79,74,190,.2)",
                    }}
                >
                    <Typography variant="overline" sx={{color: "#bff7ef", letterSpacing: ".12em", fontWeight: 800}}>
                        НАСТРОЙКА ПРОЕКТА
                    </Typography>
                    <Typography variant="h4" fontWeight={800} sx={{fontSize: {xs: 26, md: 34}, mt: .5}}>
                        {project?.name || "Критерии и веса"}
                    </Typography>
                    <Typography sx={{mt: 1, color: "rgba(255,255,255,.84)"}}>
                        Укажите направление оценки и важность каждого критерия для этого проекта.
                    </Typography>
                </Paper>

                <Stepper activeStep={0} alternativeLabel>
                    {steps.map((step) => (
                        <Step key={step}>
                            <StepLabel>{step}</StepLabel>
                        </Step>
                    ))}
                </Stepper>

                <Box>
                    <Stack
                        direction={{xs: "column", sm: "row"}}
                        sx={{alignItems: {xs: "flex-start", sm: "center"}, justifyContent: "space-between", mb: 2}}
                    >
                        <Box>
                            <Typography variant="h5" fontWeight={800}>
                                Критерии выбора
                            </Typography>
                            <Typography color="text.secondary" sx={{mt: .5}}>
                                Для benefit выбирайте максимизируемые показатели, для cost — минимизируемые.
                            </Typography>
                        </Box>
                        <Typography variant="body2" fontWeight={700} color="primary.main" sx={{mt: {xs: 1, sm: 0}}}>
                            {criteria.length} критериев
                        </Typography>
                    </Stack>

                    {error && <Alert severity="error" sx={{mb: 2}}>{error}</Alert>}
                    {loading ? (
                        <Box sx={{display: "grid", placeItems: "center", py: 9}}>
                            <CircularProgress/>
                        </Box>
                    ) : criteria.length > 0 && evaluations.length > 0 ? (
                        <CriteriaTable
                            criteria={criteria}
                            evaluations={evaluations}
                            onTypeChange={handleTypeChange}
                            onWeightChange={handleWeightChange}
                        />
                    ) : !error ? (
                        <Alert severity="warning">
                            {criteria.length === 0
                                ? "Список критериев пуст. Добавьте критерии в справочник."
                                : "Нет доступных вариантов нечётких весов."}
                        </Alert>
                    ) : null}
                </Box>

                <Stack
                    direction={{xs: "column-reverse", sm: "row"}}
                    spacing={1.5}
                    sx={{justifyContent: "space-between", pt: 1}}
                >
                    <Button
                        component={RouterLink}
                        to={`/projects/${projectId}`}
                        startIcon={<ArrowBackRoundedIcon/>}
                        sx={{textTransform: "none"}}
                    >
                        К проекту
                    </Button>
                    <Button
                        variant="contained"
                        endIcon={saving ? <CircularProgress size={18} color="inherit"/> : <SaveRoundedIcon/>}
                        onClick={handleSave}
                        disabled={loading || saving || criteria.length === 0 || evaluations.length === 0}
                        sx={{
                            textTransform: "none",
                            fontWeight: 750,
                            px: 2.5,
                            py: 1.25,
                            background: "linear-gradient(95deg,#6254df,#438be8)",
                        }}
                    >
                        Сохранить и перейти к оценкам
                    </Button>
                </Stack>
            </Stack>
        </AppShell>
    );
};

export default ProjectSettingsPage;
