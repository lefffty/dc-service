import {
    Button,
    Card,
    CardActions,
    CardContent,
    IconButton,
    Stack,
    Typography,
} from "@mui/material";
import DeleteOutlineRoundedIcon from "@mui/icons-material/DeleteOutlineRounded";
import FolderOpenRoundedIcon from "@mui/icons-material/FolderOpenRounded";
import CalendarTodayRoundedIcon from "@mui/icons-material/CalendarTodayRounded";
import {Link as RouterLink} from "react-router-dom";

const formatDate = (date) => {
    if (!date) {
        return "Дата не указана";
    }
    return new Intl.DateTimeFormat("ru-RU", {
        day: "numeric",
        month: "long",
        year: "numeric",
    }).format(new Date(date));
};

const ProjectCard = ({project, onDelete}) => (
    <Card
        sx={{
            height: "100%",
            display: "flex",
            flexDirection: "column",
            borderRadius: 3,
            border: "1px solid #e8eaff",
            boxShadow: "0 10px 28px rgba(69, 83, 147, .08)",
            transition: "transform .2s ease, box-shadow .2s ease",
            "&:hover": {
                transform: "translateY(-4px)",
                boxShadow: "0 16px 36px rgba(69, 83, 147, .15)",
            },
        }}
    >
        <CardContent sx={{p: 2.5, flexGrow: 1}}>
            <Stack direction="row" spacing={1.5} sx={{alignItems: "center", mb: 2}}>
                <Stack
                    sx={{width: 46, height: 46, borderRadius: 2, color: "#fff", background: "linear-gradient(135deg,#7367f0,#39b6d8)", display: "grid", placeItems: "center"}}
                >
                    <FolderOpenRoundedIcon/>
                </Stack>
                <Typography variant="caption" fontWeight={700} color="#7775bd">
                    ПРОЕКТ №{project.id}
                </Typography>
            </Stack>
            <Typography variant="h6" fontWeight={750} sx={{lineHeight: 1.3, overflowWrap: "anywhere"}}>
                {project.name}
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{mt: 1}}>
                Планирование расположения распределительного центра
            </Typography>
            <Stack direction="row" spacing={.75} sx={{alignItems: "center", mt: 2, color: "#7a8298"}}>
                <CalendarTodayRoundedIcon sx={{fontSize: 15}}/>
                <Typography variant="caption">
                    Создан {formatDate(project.created_at)}
                </Typography>
            </Stack>
        </CardContent>
        <CardActions sx={{px: 2.5, pb: 2.5, pt: 0, justifyContent: "space-between"}}>
            <Button
                component={RouterLink}
                to={`/projects/${project.id}`}
                variant="contained"
                endIcon={<FolderOpenRoundedIcon/>}
                sx={{
                    textTransform: "none",
                    borderRadius: 2,
                    px: 2,
                    background: "linear-gradient(95deg,#6254df,#438be8)",
                    boxShadow: "none",
                }}
            >
                Открыть проект
            </Button>
            <IconButton
                aria-label={`Удалить проект ${project.name}`}
                onClick={() => onDelete(project)}
                sx={{color: "#d04c67", backgroundColor: "#fff0f2", "&:hover": {backgroundColor: "#ffe0e6"}}}
            >
                <DeleteOutlineRoundedIcon/>
            </IconButton>
        </CardActions>
    </Card>
);

export default ProjectCard;
