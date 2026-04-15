const Button = ({ children, onClick, disabled, variant = 'primary', ...props }) => {
  const baseClass = 'btn';
  const variantClass = variant === 'secondary' ? 'reset-btn' : '';
  
  return (
    <button 
      className={`${baseClass} ${variantClass}`.trim()}
      onClick={onClick}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
};

export default Button;