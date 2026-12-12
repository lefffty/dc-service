import {useEffect, useState} from "react";
import {
    Alert,
    Box,
    Button,
    CircularProgress,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    FormControl,
    IconButton,
    InputLabel,
    MenuItem,
    Paper,
    Select,
    Stack,
    Tab,
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    Tabs,
    TextField,
    Tooltip,
    Typography,
} from "@mui/material";
import AddRoundedIcon from "@mui/icons-material/AddRounded";
import DeleteOutlineRoundedIcon from "@mui/icons-material/DeleteOutlineRounded";
import EditRoundedIcon from "@mui/icons-material/EditRounded";
import AppShell from "../components/AppShell.jsx";
import {useAuth} from "../contexts/useAuth.js";
import {
    createCriterion,
    createEvaluation,
    deleteCriterion,
    deleteEvaluation,
    getCriterions,
    getEvaluations,
    getReferenceDataErrorMessage,
    updateCriterion,
    updateEvaluation,
} from "../services/referenceData.js";

const TYPE_LABELS = {
    benefit: "Benefit — чем больше, тем лучше",
    cost: "Cost — чем меньше, тем лучше",
};

const EMPTY_CRITERION = {name: "", description: "", type: "cost"};
const EMPTY_EVALUATION = {
    name: "",
    lower_value: "",
    median_value: "",
    upper_value: "",
};

const formatNumber = (value) => Number(value).toLocaleString("ru-RU", {
    maximumFractionDigits: 4,
});

const ReferenceDataPage = () => {
    const {token} = useAuth();
    const [activeTab, setActiveTab] = useState(0);
    const [criterions, setCriterions] = useState([]);
    const [evaluations, setEvaluations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState("");
    const [notice, setNotice] = useState("");
    const [dialogOpen, setDialogOpen] = useState(false);
    const [formError, setFormError] = useState("");
    const [editingItem, setEditingItem] = useState(null);
    const [criterionForm, setCriterionForm] = useState(EMPTY_CRITERION);
    const [evaluationForm, setEvaluationForm] = useState(EMPTY_EVALUATION);
    const [itemToDelete, setItemToDelete] = useState(null);
    const [deleting, setDeleting] = useState(false);

    useEffect(() => {
        let isMounted = true;
        Promise.all([getCriterions(token), getEvaluations(token)])
            .then(([criterionData, evaluationData]) => {
                if (isMounted) {
                    setCriterions(criterionData);
                    setEvaluations(evaluationData);
                }
            })
            .catch((requestError) => {
                if (isMounted) {
                    setError(getReferenceDataErrorMessage(requestError));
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
    }, [token]);

    const isCriterionTab = activeTab === 0;
    const count = isCriterionTab ? criterions.length : evaluations.length;

    const openCreateDialog = () => {
        setEditingItem(null);
        setFormError("");
        setCriterionForm(EMPTY_CRITERION);
        setEvaluationForm(EMPTY_EVALUATION);
        setDialogOpen(true);
    };

    const openEditDialog = (item) => {
        setEditingItem(item);
        setFormError("");
        if (isCriterionTab) {
            setCriterionForm({
                name: item.name,
                description: item.description || "",
                type: item.type,
            });
        } else {
            setEvaluationForm({
                name: item.name,
                lower_value: String(item.lower_value),
                median_value: String(item.median_value),
                upper_value: String(item.upper_value),
            });
        }
        setDialogOpen(true);
    };

    const closeFormDialog = () => {
        if (!saving) {
            setDialogOpen(false);
        }
    };

    const handleSave = async () => {
        setFormError("");
        const name = isCriterionTab ? criterionForm.name.trim() : evaluationForm.name.trim();
        if (!name) {
            setFormError("Введите название.");
            return;
        }

        let payload;
        if (isCriterionTab) {
            payload = {...criterionForm, name, description: criterionForm.description.trim()};
        } else {
            const values = [
                Number(evaluationForm.lower_value),
                Number(evaluationForm.median_value),
                Number(evaluationForm.upper_value),
            ];
            if (
                [evaluationForm.lower_value, evaluationForm.median_value, evaluationForm.upper_value]
                    .some((value) => value.trim() === "")
                || values.some((value) => !Number.isFinite(value))
            ) {
                setFormError("Укажите три числовых значения оценки.");
                return;
            }
            if (!(values[0] <= values[1] && values[1] <= values[2])) {
                setFormError("Значения должны идти по порядку: нижнее ≤ центральное ≤ верхнее.");
                return;
            }
            payload = {
                name,
                lower_value: values[0],
                median_value: values[1],
                upper_value: values[2],
            };
        }

        setSaving(true);
        try {
            const savedItem = isCriterionTab
                ? (editingItem
                    ? await updateCriterion(editingItem.id, payload, token)
                    : await createCriterion(payload, token))
                : (editingItem
                    ? await updateEvaluation(editingItem.id, payload, token)
                    : await createEvaluation(payload, token));
            if (isCriterionTab) {
                setCriterions((current) => editingItem
                    ? current.map((item) => item.id === savedItem.id ? savedItem : item)
                    : [...current, savedItem]);
            } else {
                setEvaluations((current) => editingItem
                    ? current.map((item) => item.id === savedItem.id ? savedItem : item)
                    : [...current, savedItem]);
            }
            setDialogOpen(false);
            setNotice(isCriterionTab ? "Критерий сохранён." : "Оценка сохранена.");
            setError("");
        } catch (requestError) {
            setFormError(getReferenceDataErrorMessage(requestError));
        } finally {
            setSaving(false);
        }
    };

    const handleDelete = async () => {
        if (!itemToDelete) {
            return;
        }
        setDeleting(true);
        setError("");
        try {
            if (itemToDelete.kind === "criterion") {
                await deleteCriterion(itemToDelete.item.id, token);
                setCriterions((current) => current.filter((item) => item.id !== itemToDelete.item.id));
            } else {
                await deleteEvaluation(itemToDelete.item.id, token);
                setEvaluations((current) => current.filter((item) => item.id !== itemToDelete.item.id));
            }
            setNotice(itemToDelete.kind === "criterion" ? "Критерий удалён." : "Оценка удалена.");
            setItemToDelete(null);
        } catch (requestError) {
            setError(getReferenceDataErrorMessage(requestError));
        } finally {
            setDeleting(false);
        }
    };

    return (
        <AppShell>
            <Stack spacing={3}>
                <Box>
                    <Typography variant="overline" color="primary.main" fontWeight={800} letterSpacing=".12em">
                        СПРАВОЧНИКИ
                    </Typography>
                    <Typography variant="h4" fontWeight={800} sx={{mt: .5}}>
                        Критерии и оценки
                    </Typography>
                    <Typography color="text.secondary" sx={{mt: .75}}>
                        Управляйте критериями сравнения и нечёткими оценками, доступными в проектах.
                    </Typography>
                </Box>

                {error && <Alert severity="error">{error}</Alert>}
                {notice && (
                    <Alert severity="success" onClose={() => setNotice("")}>
                        {notice}
                    </Alert>
                )}

                <Paper sx={{borderRadius: 3, border: "1px solid #e6e9f4", overflow: "hidden"}}>
                    <Stack
                        direction={{xs: "column", sm: "row"}}
                        spacing={1}
                        sx={{alignItems: {sm: "center"}, justifyContent: "space-between", px: {xs: 1.5, sm: 2.5}, pt: 1}}
                    >
                        <Tabs
                            value={activeTab}
                            onChange={(_, value) => {
                                setActiveTab(value);
                                setNotice("");
                            }}
                            aria-label="Разделы справочников"
                        >
                            <Tab label={`Критерии (${criterions.length})`}/>
                            <Tab label={`Оценки (${evaluations.length})`}/>
                        </Tabs>
                        <Button
                            variant="contained"
                            startIcon={<AddRoundedIcon/>}
                            onClick={openCreateDialog}
                            sx={{textTransform: "none", fontWeight: 700, mb: {xs: 1, sm: 0}}}
                        >
                            Добавить {isCriterionTab ? "критерий" : "оценку"}
                        </Button>
                    </Stack>

                    {loading ? (
                        <Box sx={{display: "grid", placeItems: "center", py: 9}}>
                            <CircularProgress/>
                        </Box>
                    ) : count === 0 && !error ? (
                        <Box sx={{px: 3, py: 8, textAlign: "center"}}>
                            <Typography variant="h6" fontWeight={750}>
                                {isCriterionTab ? "Критериев пока нет" : "Оценок пока нет"}
                            </Typography>
                            <Typography color="text.secondary" sx={{mt: .5, mb: 2}}>
                                Добавьте первый элемент справочника, чтобы использовать его в проектах.
                            </Typography>
                            <Button variant="outlined" startIcon={<AddRoundedIcon/>} onClick={openCreateDialog}>
                                Добавить {isCriterionTab ? "критерий" : "оценку"}
                            </Button>
                        </Box>
                    ) : count === 0 ? null : (
                        <TableContainer>
                            <Table aria-label={isCriterionTab ? "Список критериев" : "Список оценок"}>
                                <TableHead>
                                    <TableRow sx={{backgroundColor: "#f5f6ff"}}>
                                        <TableCell sx={{fontWeight: 800, width: 72}}>ID</TableCell>
                                        <TableCell sx={{fontWeight: 800}}>Название</TableCell>
                                        {isCriterionTab ? (
                                            <>
                                                <TableCell sx={{fontWeight: 800}}>Описание</TableCell>
                                                <TableCell sx={{fontWeight: 800}}>Тип</TableCell>
                                            </>
                                        ) : (
                                            <TableCell sx={{fontWeight: 800}}>Нечёткое число (нижнее, центральное, верхнее)</TableCell>
                                        )}
                                        <TableCell align="right" sx={{fontWeight: 800, width: 112}}>Действия</TableCell>
                                    </TableRow>
                                </TableHead>
                                <TableBody>
                                    {(isCriterionTab ? criterions : evaluations).map((item) => (
                                        <TableRow key={item.id} hover>
                                            <TableCell sx={{color: "text.secondary"}}>{item.id}</TableCell>
                                            <TableCell sx={{fontWeight: 700}}>{item.name}</TableCell>
                                            {isCriterionTab ? (
                                                <>
                                                    <TableCell sx={{maxWidth: 420, whiteSpace: "normal"}}>
                                                        {item.description || "—"}
                                                    </TableCell>
                                                    <TableCell>
                                                        <Typography
                                                            variant="body2"
                                                            fontWeight={700}
                                                            color={item.type === "benefit" ? "success.main" : "error.main"}
                                                        >
                                                            {item.type === "benefit" ? "Benefit" : "Cost"}
                                                        </Typography>
                                                    </TableCell>
                                                </>
                                            ) : (
                                                <TableCell>
                                                    ({formatNumber(item.lower_value)}, {formatNumber(item.median_value)}, {formatNumber(item.upper_value)})
                                                </TableCell>
                                            )}
                                            <TableCell align="right">
                                                <Tooltip title="Редактировать">
                                                    <IconButton
                                                        aria-label={`Редактировать ${isCriterionTab ? "критерий" : "оценку"} ${item.name}`}
                                                        onClick={() => openEditDialog(item)}
                                                        size="small"
                                                    >
                                                        <EditRoundedIcon fontSize="small"/>
                                                    </IconButton>
                                                </Tooltip>
                                                <Tooltip title="Удалить">
                                                    <IconButton
                                                        aria-label={`Удалить ${isCriterionTab ? "критерий" : "оценку"} ${item.name}`}
                                                        onClick={() => setItemToDelete({
                                                            kind: isCriterionTab ? "criterion" : "evaluation",
                                                            item,
                                                        })}
                                                        size="small"
                                                        color="error"
                                                    >
                                                        <DeleteOutlineRoundedIcon fontSize="small"/>
                                                    </IconButton>
                                                </Tooltip>
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </TableContainer>
                    )}
                </Paper>
            </Stack>

            <Dialog open={dialogOpen} onClose={closeFormDialog} fullWidth maxWidth="sm">
                <DialogTitle>
                    {editingItem ? "Редактировать" : "Добавить"} {isCriterionTab ? "критерий" : "оценку"}
                </DialogTitle>
                <DialogContent>
                    <Stack spacing={2} sx={{pt: 1}}>
                        {formError && <Alert severity="error">{formError}</Alert>}
                        {isCriterionTab ? (
                            <>
                                <TextField
                                    autoFocus
                                    label="Название критерия"
                                    value={criterionForm.name}
                                    onChange={(event) => setCriterionForm((current) => ({...current, name: event.target.value}))}
                                    required
                                    fullWidth
                                />
                                <TextField
                                    label="Описание"
                                    value={criterionForm.description}
                                    onChange={(event) => setCriterionForm((current) => ({...current, description: event.target.value}))}
                                    multiline
                                    minRows={2}
                                    fullWidth
                                />
                                <FormControl fullWidth>
                                    <InputLabel id="criterion-type-label">Тип критерия</InputLabel>
                                    <Select
                                        labelId="criterion-type-label"
                                        label="Тип критерия"
                                        value={criterionForm.type}
                                        onChange={(event) => setCriterionForm((current) => ({...current, type: event.target.value}))}
                                    >
                                        <MenuItem value="cost">{TYPE_LABELS.cost}</MenuItem>
                                        <MenuItem value="benefit">{TYPE_LABELS.benefit}</MenuItem>
                                    </Select>
                                </FormControl>
                            </>
                        ) : (
                            <>
                                <TextField
                                    autoFocus
                                    label="Название оценки"
                                    value={evaluationForm.name}
                                    onChange={(event) => setEvaluationForm((current) => ({...current, name: event.target.value}))}
                                    required
                                    fullWidth
                                />
                                <Typography variant="body2" color="text.secondary">
                                    Введите параметры треугольного нечёткого числа в порядке возрастания.
                                </Typography>
                                <Stack direction={{xs: "column", sm: "row"}} spacing={2}>
                                    <TextField
                                        label="Нижнее значение"
                                        type="number"
                                        value={evaluationForm.lower_value}
                                        onChange={(event) => setEvaluationForm((current) => ({...current, lower_value: event.target.value}))}
                                        slotProps={{htmlInput: {step: "any"}}}
                                        required
                                        fullWidth
                                    />
                                    <TextField
                                        label="Центральное значение"
                                        type="number"
                                        value={evaluationForm.median_value}
                                        onChange={(event) => setEvaluationForm((current) => ({...current, median_value: event.target.value}))}
                                        slotProps={{htmlInput: {step: "any"}}}
                                        required
                                        fullWidth
                                    />
                                    <TextField
                                        label="Верхнее значение"
                                        type="number"
                                        value={evaluationForm.upper_value}
                                        onChange={(event) => setEvaluationForm((current) => ({...current, upper_value: event.target.value}))}
                                        slotProps={{htmlInput: {step: "any"}}}
                                        required
                                        fullWidth
                                    />
                                </Stack>
                            </>
                        )}
                    </Stack>
                </DialogContent>
                <DialogActions sx={{px: 3, pb: 2.5}}>
                    <Button onClick={closeFormDialog} disabled={saving}>Отмена</Button>
                    <Button variant="contained" onClick={handleSave} disabled={saving}>
                        {saving ? <CircularProgress size={20} color="inherit"/> : "Сохранить"}
                    </Button>
                </DialogActions>
            </Dialog>

            <Dialog
                open={Boolean(itemToDelete)}
                onClose={() => !deleting && setItemToDelete(null)}
            >
                <DialogTitle>
                    Удалить {itemToDelete?.kind === "criterion" ? "критерий" : "оценку"} «{itemToDelete?.item.name}»?
                </DialogTitle>
                <DialogContent>
                    <Typography color="text.secondary">
                        Если элемент уже используется в проектах, сервер может запретить удаление.
                    </Typography>
                </DialogContent>
                <DialogActions sx={{px: 3, pb: 2}}>
                    <Button onClick={() => setItemToDelete(null)} disabled={deleting}>Отмена</Button>
                    <Button color="error" variant="contained" onClick={handleDelete} disabled={deleting}>
                        {deleting ? <CircularProgress size={20} color="inherit"/> : "Удалить"}
                    </Button>
                </DialogActions>
            </Dialog>
        </AppShell>
    );
};

export default ReferenceDataPage;
