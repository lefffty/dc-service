import {Box, Button, LinearProgress, Paper, Stack, Typography} from "@mui/material";
import CalculateRoundedIcon from "@mui/icons-material/CalculateRounded";
import SaveRoundedIcon from "@mui/icons-material/SaveRounded";

const CalculateActionBar = ({
    completed,
    total,
    saving,
    calculating,
    onSave,
    onCalculate,
}) => {
    const busy = saving || calculating;
    const ready = total > 0 && completed === total;

    return (
        <Paper
            sx={{
                p: {xs: 2, sm: 2.5},
                borderRadius: 3,
                border: "1px solid #e6e9f4",
                boxShadow: "0 8px 26px rgba(44,58,112,.06)",
            }}
        >
            {busy && <LinearProgress sx={{mb: 2, borderRadius: 2}}/>}
            <Stack
                direction={{xs: "column", md: "row"}}
                spacing={2}
                sx={{alignItems: {md: "center"}, justifyContent: "space-between"}}
            >
                <Box>
                    <Typography fontWeight={800}>
                        {ready ? "Матрица готова к расчёту" : "Заполните все ячейки матрицы"}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{mt: .4}}>
                        Заполнено {completed} из {total} оценок
                    </Typography>
                </Box>
                <Stack direction={{xs: "column", sm: "row"}} spacing={1.25} sx={{width: {xs: "100%", md: "auto"}}}>
                    <Button
                        variant="outlined"
                        startIcon={<SaveRoundedIcon/>}
                        onClick={onSave}
                        disabled={!ready || busy}
                        sx={{textTransform: "none", fontWeight: 700}}
                    >
                        {saving ? "Сохранение..." : "Сохранить оценки"}
                    </Button>
                    <Button
                        variant="contained"
                        startIcon={<CalculateRoundedIcon/>}
                        onClick={onCalculate}
                        disabled={!ready || busy}
                        sx={{
                            textTransform: "none",
                            fontWeight: 750,
                            background: "linear-gradient(95deg,#6254df,#438be8)",
                        }}
                    >
                        {calculating ? "Выполняется расчёт..." : "Рассчитать Fuzzy TOPSIS"}
                    </Button>
                </Stack>
            </Stack>
        </Paper>
    );
};

export default CalculateActionBar;
