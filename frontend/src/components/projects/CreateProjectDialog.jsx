import {useState} from "react";
import {
    Alert,
    Button,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    Stack,
    TextField,
} from "@mui/material";
import {getProjectApiErrorMessage} from "../../services/projects.js";

const CreateProjectDialog = ({open, onClose, onCreate}) => {
    const [name, setName] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleClose = () => {
        if (!loading) {
            setName("");
            setError("");
            onClose();
        }
    };

    const handleSubmit = async (event) => {
        event.preventDefault();
        setError("");
        setLoading(true);
        try {
            await onCreate(name.trim());
            setName("");
            onClose();
        } catch (requestError) {
            setError(getProjectApiErrorMessage(requestError));
        } finally {
            setLoading(false);
        }
    };

    return (
        <Dialog open={open} onClose={handleClose} fullWidth maxWidth="sm">
            <form onSubmit={handleSubmit}>
                <DialogTitle fontWeight={800}>Новый проект</DialogTitle>
                <DialogContent>
                    <Stack spacing={2} sx={{pt: 1}}>
                        {error && <Alert severity="error">{error}</Alert>}
                        <TextField
                            autoFocus
                            label="Название проекта"
                            placeholder="Например, РЦ Москва 2026"
                            value={name}
                            onChange={(event) => setName(event.target.value)}
                            required
                            fullWidth
                        />
                    </Stack>
                </DialogContent>
                <DialogActions sx={{px: 3, pb: 2.5}}>
                    <Button onClick={handleClose} disabled={loading}>Отмена</Button>
                    <Button type="submit" variant="contained" disabled={loading || !name.trim()}>
                        {loading ? "Создание..." : "Создать проект"}
                    </Button>
                </DialogActions>
            </form>
        </Dialog>
    );
};

export default CreateProjectDialog;
