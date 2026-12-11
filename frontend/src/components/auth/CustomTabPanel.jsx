import Box from "@mui/material/Box";

const CustomTabPanel = ({children, value, index, handleSubmit, ...other}) => {
    const isActive = value === index;

    return (
        <div
            role="tabpanel"
            hidden={!isActive}
            id={`auth-panel-${index === 0 ? "login" : "signup"}`}
            aria-labelledby={`auth-tab-${index === 0 ? "login" : "signup"}`}
            {...other}
        >
            {isActive && (
                <Box sx={{mt: 3}} component={"form"} onSubmit={handleSubmit}>
                    {children}
                </Box>
            )}
        </div>
    );
}

export default CustomTabPanel;