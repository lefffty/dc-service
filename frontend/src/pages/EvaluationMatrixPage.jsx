import {useEffect, useMemo, useState} from "react";
import {
    Alert,
    Box,
    Breadcrumbs,
    Button,
    CircularProgress,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    Link,
    Paper,
    Snackbar,
    Stack,
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableRow,
    TextField,
    Typography,
} from "@mui/material";
import AddLocationAltRoundedIcon from "@mui/icons-material/AddLocationAltRounded";
import ArrowBackRoundedIcon from "@mui/icons-material/ArrowBackRounded";
import {Link as RouterLink, useLocation, useParams} from "react-router-dom";
import AppShell from "../components/AppShell.jsx";
import CalculateActionBar from "../components/evaluation-matrix/CalculateActionBar.jsx";
import FuzzyEvaluationMatrix from "../components/evaluation-matrix/FuzzyEvaluationMatrix.jsx";
import {useAuth} from "../contexts/useAuth.js";
import {
    addProjectAlternative,
    calculateProject,
    createAlternative,
    getProject,
    getProjectAlternatives,
    getProjectApiErrorMessage,
    getProjectMatrix,
    getProjectSettings,
    getWeightOptions,
    updateProjectMatrix,
} from "../services/projects.js";

const EMPTY_ALTERNATIVE = {
    name: "",
    city: "",
    region: "",
    address: "",
    latitude: "",
    longitude: "",
};

const EvaluationMatrixPage = () => {
    const {projectId} = useParams();
    const location = useLocation();
    const {token} = useAuth();
    const [project, setProject] = useState(null);
    const [criteria, setCriteria] = useState([]);
    const [evaluations, setEvaluations] = useState([]);
    const [alternatives, setAlternatives] = useState([]);
    const [matrix, setMatrix] = useState({});
    const [results, setResults] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [calculating, setCalculating] = useState(false);
    const [error, setError] = useState("");
    const [notice, setNotice] = useState(
        location.state?.criteriaSaved ? "Настройки критериев сохранены. Теперь заполните матрицу оценок." : "",
    );
    const [alternativeDialogOpen, setAlternativeDialogOpen] = useState(false);
    const [alternativeForm, setAlternativeForm] = useState(EMPTY_ALTERNATIVE);
    const [alternativeFormError, setAlternativeFormError] = useState("");
    const [creatingAlternative, setCreatingAlternative] = useState(false);

    useEffect(() => {
        let isMounted = true;
        Promise.all([
            getProject(projectId, token),
            getProjectSettings(projectId, token),
            getWeightOptions(token),
            getProjectAlternatives(projectId, token),
            getProjectMatrix(projectId, token),
        ])
            .then(([projectData, criterionData, evaluationData, alternativeData, matrixData]) => {
                if (!isMounted) {
                    return;
                }
                setProject(projectData);
                setCriteria(criterionData);
                setEvaluations(
                    [...evaluationData].sort((a, b) => a.median_value - b.median_value),
                );
                setAlternatives(alternativeData);
                setMatrix(Object.fromEntries(matrixData.map((item) => [
                    `${item.alternative_id}:${item.criterion_id}`,
                    item.evaluation_id,
                ])));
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

    const total = alternatives.length * criteria.length;
    const completed = useMemo(
        () => alternatives.reduce(
            (count, alternative) => count + criteria.filter(
                (criterion) => matrix[`${alternative.id}:${criterion.criterion_id}`],
            ).length,
            0,
        ),
        [alternatives, criteria, matrix],
    );
    const missingWeights = criteria.filter((criterion) => !criterion.weight_id);
    const matrixItems = () => alternatives.flatMap((alternative) => criteria
        .map((criterion) => ({
            alternative_id: alternative.id,
            criterion_id: criterion.criterion_id,
            evaluation_id: matrix[`${alternative.id}:${criterion.criterion_id}`],
        }))
        .filter((item) => item.evaluation_id));

    const handleCellChange = (alternativeId, criterionId, evaluationId) => {
        const key = `${alternativeId}:${criterionId}`;
        setMatrix((current) => {
            const next = {...current};
            if (evaluationId) {
                next[key] = evaluationId;
            } else {
                delete next[key];
            }
            return next;
        });
        setResults([]);
    };

    const ensureReady = () => {
        if (alternatives.length === 0) {
            setError("Добавьте хотя бы одну локацию в проект.");
            return false;
        }
        if (criteria.length === 0) {
            setError("Сначала настройте критерии проекта.");
            return false;
        }
        if (missingWeights.length > 0) {
            setError("Сначала задайте веса всем критериям на странице настройки проекта.");
            return false;
        }
        if (completed !== total) {
            setError(`Заполните все оценки. Осталось ячеек: ${total - completed}.`);
            return false;
        }
        return true;
    };

    const saveMatrix = async () => {
        await updateProjectMatrix(projectId, matrixItems(), token);
    };

    const handleSave = async () => {
        if (!ensureReady()) {
            return;
        }
        setSaving(true);
        setError("");
        try {
            await saveMatrix();
            setNotice("Матрица экспертных оценок сохранена.");
        } catch (requestError) {
            setError(getProjectApiErrorMessage(requestError));
        } finally {
            setSaving(false);
        }
    };

    const handleCalculate = async () => {
        if (!ensureReady()) {
            return;
        }
        setCalculating(true);
        setError("");
        try {
            await saveMatrix();
            const calculationResults = await calculateProject(projectId, token);
            setResults(calculationResults);
            const bestResult = calculationResults[0];
            const bestAlternative = alternatives.find(
                (alternative) => alternative.id === bestResult?.alternative_id,
            );
            setNotice(
                bestAlternative
                    ? `Расчёт завершён. Лучший результат: ${bestAlternative.name}.`
                    : "Расчёт Fuzzy TOPSIS успешно завершён.",
            );
        } catch (requestError) {
            setError(getProjectApiErrorMessage(requestError));
        } finally {
            setCalculating(false);
        }
    };

    const handleCreateAlternative = async () => {
        setAlternativeFormError("");
        const requiredFields = ["name", "city", "region", "address"];
        if (requiredFields.some((field) => !alternativeForm[field].trim())) {
            setAlternativeFormError("Заполните название локации, город, регион и адрес.");
            return;
        }
        const latitude = Number(alternativeForm.latitude);
        const longitude = Number(alternativeForm.longitude);
        if (
            alternativeForm.latitude.trim() === ""
            || alternativeForm.longitude.trim() === ""
            || !Number.isFinite(latitude)
            || !Number.isFinite(longitude)
            || latitude < -90
            || latitude > 90
            || longitude < -180
            || longitude > 180
        ) {
            setAlternativeFormError("Укажите корректные координаты: широта от −90 до 90, долгота от −180 до 180.");
            return;
        }

        setCreatingAlternative(true);
        setAlternativeFormError("");
        try {
            const alternative = await createAlternative({
                ...alternativeForm,
                name: alternativeForm.name.trim(),
                city: alternativeForm.city.trim(),
                region: alternativeForm.region.trim(),
                address: alternativeForm.address.trim(),
                latitude,
                longitude,
            }, token);
            await addProjectAlternative(projectId, alternative.id, token);
            setAlternatives((current) => [...current, alternative]);
            setAlternativeDialogOpen(false);
            setAlternativeForm(EMPTY_ALTERNATIVE);
            setNotice(`Локация «${alternative.name}» добавлена в проект.`);
            setError("");
        } catch (requestError) {
            setAlternativeFormError(getProjectApiErrorMessage(requestError));
        } finally {
            setCreatingAlternative(false);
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
                    <Typography color="text.primary">Экспертные оценки</Typography>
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
                        ЭТАП 2 · ЭКСПЕРТНЫЕ ОЦЕНКИ
                    </Typography>
                    <Typography variant="h4" fontWeight={800} sx={{fontSize: {xs: 26, md: 34}, mt: .5}}>
                        {project?.name || "Матрица оценок"}
                    </Typography>
                    <Typography sx={{mt: 1, color: "rgba(255,255,255,.84)"}}>
                        Оцените каждую локацию по критериям, затем запустите Fuzzy TOPSIS.
                    </Typography>
                </Paper>

                <Stack direction={{xs: "column", sm: "row"}} spacing={1.5} sx={{alignItems: {sm: "center"}, justifyContent: "space-between"}}>
                    <Box>
                        <Typography variant="h5" fontWeight={800}>Матрица экспертных оценок</Typography>
                        <Typography color="text.secondary" sx={{mt: .5}}>
                            Более высокие оценки подсвечиваются зелёным, более низкие — красным.
                        </Typography>
                    </Box>
                    <Button
                        variant="outlined"
                        startIcon={<AddLocationAltRoundedIcon/>}
                        onClick={() => {
                            setAlternativeFormError("");
                            setAlternativeDialogOpen(true);
                        }}
                        sx={{textTransform: "none", fontWeight: 700, whiteSpace: "nowrap"}}
                    >
                        Добавить локацию
                    </Button>
                </Stack>

                {error && <Alert severity="error">{error}</Alert>}
                {loading ? (
                    <Box sx={{display: "grid", placeItems: "center", py: 9}}>
                        <CircularProgress/>
                    </Box>
                ) : criteria.length === 0 ? (
                    <Alert
                        severity="warning"
                        action={
                            <Button
                                component={RouterLink}
                                to={`/projects/${projectId}/settings`}
                                color="inherit"
                                size="small"
                            >
                                Настроить критерии
                            </Button>
                        }
                    >
                        Для ввода оценок нужны критерии проекта.
                    </Alert>
                ) : missingWeights.length > 0 ? (
                    <Alert
                        severity="warning"
                        action={
                            <Button
                                component={RouterLink}
                                to={`/projects/${projectId}/settings`}
                                color="inherit"
                                size="small"
                            >
                                Настроить веса
                            </Button>
                        }
                    >
                        Не заданы веса для {missingWeights.length} критериев. Сначала завершите настройку проекта.
                    </Alert>
                ) : alternatives.length === 0 ? (
                    <Alert severity="info">
                        В проекте пока нет локаций. Добавьте локацию, чтобы начать заполнять матрицу.
                    </Alert>
                ) : evaluations.length === 0 ? (
                    <Alert severity="warning">
                        Нет доступных лингвистических оценок. Добавьте оценки в разделе «Критерии и оценки».
                    </Alert>
                ) : (
                    <>
                        <FuzzyEvaluationMatrix
                            alternatives={alternatives}
                            criteria={criteria}
                            evaluations={evaluations}
                            values={matrix}
                            onChange={handleCellChange}
                        />
                        <CalculateActionBar
                            completed={completed}
                            total={total}
                            saving={saving}
                            calculating={calculating}
                            onSave={handleSave}
                            onCalculate={handleCalculate}
                        />
                    </>
                )}

                {results.length > 0 && (
                    <Paper sx={{p: {xs: 2, sm: 2.5}, borderRadius: 3, border: "1px solid #e6e9f4"}}>
                        <Typography variant="h6" fontWeight={800} sx={{mb: 1.5}}>
                            Результаты расчёта
                        </Typography>
                        <Table size="small" aria-label="Результаты Fuzzy TOPSIS">
                            <TableHead>
                                <TableRow>
                                    <TableCell>Место</TableCell>
                                    <TableCell>Локация</TableCell>
                                    <TableCell align="right">CC score</TableCell>
                                </TableRow>
                            </TableHead>
                            <TableBody>
                                {results.map((result) => (
                                    <TableRow key={result.alternative_id}>
                                        <TableCell>{result.rank}</TableCell>
                                        <TableCell>
                                            {alternatives.find((item) => item.id === result.alternative_id)?.name
                                                || `Локация ${result.alternative_id}`}
                                        </TableCell>
                                        <TableCell align="right">{Number(result.cc_score).toFixed(4)}</TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    </Paper>
                )}

                <Button
                    component={RouterLink}
                    to={`/projects/${projectId}`}
                    startIcon={<ArrowBackRoundedIcon/>}
                    sx={{alignSelf: "flex-start", textTransform: "none"}}
                >
                    К этапам проекта
                </Button>
            </Stack>

            <Dialog
                open={alternativeDialogOpen}
                onClose={() => !creatingAlternative && setAlternativeDialogOpen(false)}
                fullWidth
                maxWidth="sm"
            >
                <DialogTitle>Добавить локацию в проект</DialogTitle>
                <DialogContent>
                    <Stack spacing={2} sx={{pt: 1}}>
                        {alternativeFormError && <Alert severity="error">{alternativeFormError}</Alert>}
                        <TextField
                            label="Название локации"
                            value={alternativeForm.name}
                            onChange={(event) => setAlternativeForm((current) => ({...current, name: event.target.value}))}
                            required
                            fullWidth
                        />
                        <Stack direction={{xs: "column", sm: "row"}} spacing={2}>
                            <TextField
                                label="Город"
                                value={alternativeForm.city}
                                onChange={(event) => setAlternativeForm((current) => ({...current, city: event.target.value}))}
                                required
                                fullWidth
                            />
                            <TextField
                                label="Регион"
                                value={alternativeForm.region}
                                onChange={(event) => setAlternativeForm((current) => ({...current, region: event.target.value}))}
                                required
                                fullWidth
                            />
                        </Stack>
                        <TextField
                            label="Адрес"
                            value={alternativeForm.address}
                            onChange={(event) => setAlternativeForm((current) => ({...current, address: event.target.value}))}
                            required
                            fullWidth
                        />
                        <Stack direction={{xs: "column", sm: "row"}} spacing={2}>
                            <TextField
                                label="Широта"
                                type="number"
                                value={alternativeForm.latitude}
                                onChange={(event) => setAlternativeForm((current) => ({...current, latitude: event.target.value}))}
                                slotProps={{htmlInput: {step: "any", min: -90, max: 90}}}
                                required
                                fullWidth
                            />
                            <TextField
                                label="Долгота"
                                type="number"
                                value={alternativeForm.longitude}
                                onChange={(event) => setAlternativeForm((current) => ({...current, longitude: event.target.value}))}
                                slotProps={{htmlInput: {step: "any", min: -180, max: 180}}}
                                required
                                fullWidth
                            />
                        </Stack>
                    </Stack>
                </DialogContent>
                <DialogActions sx={{px: 3, pb: 2.5}}>
                    <Button onClick={() => setAlternativeDialogOpen(false)} disabled={creatingAlternative}>
                        Отмена
                    </Button>
                    <Button variant="contained" onClick={handleCreateAlternative} disabled={creatingAlternative}>
                        {creatingAlternative ? <CircularProgress size={20} color="inherit"/> : "Создать и добавить"}
                    </Button>
                </DialogActions>
            </Dialog>

            <Snackbar
                open={Boolean(notice)}
                autoHideDuration={6000}
                onClose={() => setNotice("")}
                anchorOrigin={{vertical: "bottom", horizontal: "center"}}
            >
                <Alert onClose={() => setNotice("")} severity="success" variant="filled" sx={{width: "100%"}}>
                    {notice}
                </Alert>
            </Snackbar>
        </AppShell>
    );
};

export default EvaluationMatrixPage;
